"""Prueba los puntos de entrada de Prolog usados por la interfaz."""
import csv
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cliente import ClienteProlog, ErrorKori, RAIZ


class Verificacion(unittest.TestCase):
    def setUp(self):
        carpeta = tempfile.TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        self.diario = Path(carpeta.name) / "prueba.db"
        self.cliente = ClienteProlog(self.diario)

    def test_catalogo_y_csv_coinciden(self):
        catalogo = self.cliente.pedir("datasets")
        self.assertEqual([r["id"] for r in catalogo], ["poblacion", "nacimientos", "defunciones"])
        for registro, total in zip(catalogo, (1890, 30, 408)):
            dataset = registro["id"]
            with self.subTest(dataset=dataset):
                columnas = self.cliente.pedir("columnas", dataset=dataset)
                with (RAIZ / "datos" / f"{dataset}.csv").open(encoding="utf-8", newline="") as archivo:
                    lector = csv.DictReader(archivo)
                    self.assertEqual(lector.fieldnames, [r["columna"] for r in columnas])
                    self.assertEqual(sum(1 for _ in lector), total)

    def test_roles_y_suma(self):
        campos = {"dataset": "defunciones"}
        for accion, esperado in {
            "medidas": {"defunciones", "poblacion_referencia", "tasa_mortalidad"},
            "dimensiones": {"provincia_residencia", "anio_ocurrencia"},
            "atributos": {"unidad_tasa"},
            "sumables": {"defunciones", "poblacion_referencia"},
        }.items():
            self.assertEqual({r["columna"] for r in self.cliente.pedir(accion, **campos)}, esperado)
        operacion = self.cliente.pedir("operacion", columna="  TASA MORTALIDAD ", **campos)
        self.assertEqual(operacion[0]["estado"], "recomendado")
        self.assertIn("sin agregarlo", operacion[0]["recomendacion"])
        self.assertEqual(operacion[0]["rol"], "medida")
        self.assertEqual(operacion[0]["tipo"], "decimal")
        self.assertEqual(operacion[0]["agregacion"], "ninguna")
        self.assertIn("denominadores", operacion[0]["descripcion"])
        desconocida = self.cliente.pedir("operacion", columna="columna_inexistente", **campos)[0]
        self.assertEqual(desconocida["origen"], "desconocida")
        self.assertEqual(desconocida["estado"], "desconocido")
        for fila in self.cliente.pedir("sumables", **campos):
            self.assertEqual((fila["rol"], fila["agregacion"]), ("medida", "suma"))

    def test_jerarquia_en_ambos_sentidos(self):
        superiores = self.cliente.pedir("superiores", concepto="Cantón")
        self.assertEqual({r["concepto"] for r in superiores}, {"provincia", "pais"})
        inferiores = self.cliente.pedir("inferiores", concepto="país")
        self.assertEqual({r["concepto"] for r in inferiores}, {"parroquia", "canton", "provincia"})
        self.assertEqual(self.cliente.pedir("superiores", concepto="inexistente"), [])

    def test_dimension_compartida_sin_duplicados(self):
        filas = self.cliente.pedir("compartidas", dataset="poblacion", segundo="nacimientos")
        self.assertEqual([r["concepto"] for r in filas], ["anio", "canton", "provincia", "sexo"])

    def test_clasificacion_y_reinicio(self):
        campos = {"dataset": "poblacion", "columnas": "habitantes, unidad_poblacion, provincia"}
        previo = self.cliente.pedir("clasificar", **campos)
        self.assertEqual([r["origen"] for r in previo], ["fuente", "desconocida", "fuente"])
        nueva = dict(dataset="poblacion", columna="Unidad población", rol="atributo", tipo="texto",
                     agregacion="ninguna", concepto="", descripcion="Número de personas.")
        self.assertEqual(self.cliente.pedir("aprender", **nueva), "guardada")

        reiniciado = ClienteProlog(self.diario)
        posterior = reiniciado.pedir("clasificar", **campos)
        self.assertEqual([r["origen"] for r in posterior], ["fuente", "aprendida", "fuente"])
        atributos = reiniciado.pedir("atributos", dataset="poblacion")
        self.assertIn(posterior[1], atributos)
        self.assertIn("fuente", [columna["origen"] for columna in atributos])
        self.assertEqual(reiniciado.pedir("aprender", **nueva), "existente")
        self.assertEqual(reiniciado.pedir("aprendidas", dataset="poblacion"), [posterior[1]])
        with self.assertRaisesRegex(ErrorKori, "Ya existe"):
            reiniciado.pedir("aprender", **(nueva | {"descripcion": "Otro significado"}))

    def test_rechaza_datos_invalidos(self):
        nueva = dict(dataset="poblacion", columna="nueva", rol="dimension", tipo="entero",
                     agregacion="ninguna", concepto="", descripcion="Descripción válida.")
        with self.assertRaisesRegex(ErrorKori, "catálogo original"):
            self.cliente.pedir("aprender", **(nueva | {"columna": "anio"}))
        with self.assertRaisesRegex(ErrorKori, "medidas numéricas"):
            self.cliente.pedir("aprender", **(nueva | {"agregacion": "suma"}))
        with self.assertRaisesRegex(ErrorKori, "Dataset desconocido"):
            self.cliente.pedir("columnas", dataset="inexistente")
        self.assertEqual(self.cliente.pedir("aprendidas", dataset="poblacion"), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
