"""Reconstruye las tres tablas analizadas a partir de los libros oficiales."""
import argparse
import csv
import hashlib
from pathlib import Path
from urllib.request import urlretrieve

import openpyxl

CARPETA = Path(__file__).resolve().parent
DOMINIO = "https://www.ecuadorencifras.gob.ec/documentos/web-inec/Poblacion_y_Demografia/"
FUENTES = {
    "pob": (
        "Proyecciones_Poblacionales/censo_2022/revision_2024_areas/Tabulados_Estimacion_Proyeccion_v2.xlsx",
        "35dba440e116cad9e606d58960c1c27affc690392f6a29eacf651309bc5e01cd",
    ),
    "nac": (
        "Nacimientos_Defunciones/2024/Tabulados_series_historicas_ENV_EDF_2024_vf.xlsx",
        "fa2d677df1e08fcd824b4a991b4ae10b2678f8830ca361961dcd2e26a811a7ff",
    ),
    "def": (
        "Defunciones_Generales/2024/Tabulados_y_series_EDG_2024_VF.xlsx",
        "7cab0c22d7cd32b81b0e7309d546a995819ac7b7d04c468446e90f1791d61607",
    ),
}


def abrir_libro(clave, carpeta):
    ruta, huella = FUENTES[clave]
    archivo = carpeta / f"{clave}.xlsx"
    if not archivo.exists():
        pendiente = archivo.with_suffix(".part")
        urlretrieve(DOMINIO + ruta, pendiente)
        pendiente.replace(archivo)
    with archivo.open("rb") as entrada:
        if hashlib.file_digest(entrada, "sha256").hexdigest() != huella:
            raise ValueError(f"{archivo} no coincide con la versión original verificada.")
    return openpyxl.load_workbook(archivo, read_only=True, data_only=True)


def escribir(salida, nombre, cabecera, filas):
    with (salida / f"{nombre}.csv").open("w", newline="", encoding="utf-8") as archivo:
        escritor = csv.writer(archivo, lineterminator="\n")
        escritor.writerow(cabecera)
        escritor.writerows(filas)


def filas_poblacion(hoja):
    # Hoja 3.2: las columnas AQ–AY contienen las cifras de 2022 a 2024.
    for fila in hoja.iter_rows(min_row=16, max_col=51, values_only=True):
        cod_provincia, provincia, cod_canton, canton, edad = fila[1:6]
        if str(cod_provincia).zfill(2) != "01" or not edad or edad.strip() == "Total":
            continue
        for anio, inicio, clase in ((2022, 42, "estimación"), (2023, 45, "proyección"), (2024, 48, "proyección")):
            for i, sexo in enumerate(("Hombre", "Mujer")):
                yield (str(cod_provincia).zfill(2), provincia.strip(), str(cod_canton).zfill(4),
                       canton.strip(), edad.strip(), anio, sexo, fila[inicio + i], clase)


def filas_nacimientos(hoja):
    # Filas 9–23: bloque cantonal de Azuay, sin el subtotal de la fila 8.
    for _, canton, _, hombres, mujeres in hoja.iter_rows(
        min_row=9, max_row=23, max_col=5, values_only=True
    ):
        for sexo, valor in (("Hombre", hombres), ("Mujer", mujeres)):
            yield ("Azuay", canton.strip(), 2024, sexo, valor, "provisional")


def filas_defunciones(hoja):
    # Se excluyen total nacional, regiones y exterior. C:S, T:AJ y AK:BA
    # contienen respectivamente conteos, denominadores y tasas.
    for fila in hoja.iter_rows(min_row=8, max_row=34, max_col=53, values_only=True):
        provincia = fila[1].strip()
        if provincia.startswith("Región "):
            continue
        for indice, anio in enumerate(range(2008, 2025)):
            yield (provincia, anio, fila[2 + indice], fila[19 + indice],
                   fila[36 + indice], "por 1000 habitantes")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--originales", type=Path, default=CARPETA / "originales")
    parser.add_argument("--salida", type=Path, default=CARPETA)
    args = parser.parse_args()
    args.originales.mkdir(parents=True, exist_ok=True)
    args.salida.mkdir(parents=True, exist_ok=True)

    libros = [
        ("pob", "3.2", "poblacion",
         "codigo_provincia provincia codigo_canton canton grupo_edad anio sexo habitantes clase_cifra", filas_poblacion),
        ("nac", "3.1.3", "nacimientos",
         "provincia_madre canton_madre anio sexo_nacido nacidos_vivos estado_cifra", filas_nacimientos),
        ("def", "1.2.1", "defunciones",
         "provincia_residencia anio_ocurrencia defunciones poblacion_referencia tasa_mortalidad unidad_tasa", filas_defunciones),
    ]
    for clave, hoja, nombre, columnas, extraer in libros:
        libro = abrir_libro(clave, args.originales)
        try:
            escribir(args.salida, nombre, columnas.split(), extraer(libro[hoja]))
        finally:
            libro.close()


if __name__ == "__main__":
    main()
