# KORI PD1 · Catálogo semántico en SWI-Prolog

La aplicación describe las columnas de tres tablas públicas del INEC con los roles medida, dimensión y atributo. Tkinter envía solicitudes JSON a SWI-Prolog. Los hechos, las reglas, las jerarquías, la evaluación y el aprendizaje viven en Prolog. El sistema consulta metadatos y recomienda operaciones. La ejecución de agregaciones sobre las filas queda fuera del alcance de este catálogo.

## Versiones y dependencias

| Componente | Versión de referencia | Uso |
|---|---|---|
| Python | 3.12.16 en la verificación de integración | Interfaz, comunicación con Prolog, extracción y pruebas. |
| SWI-Prolog | 9.2.9 en la verificación de integración | Base de conocimiento, reglas, consultas y aprendizaje persistente. |
| Tkinter | Tk 9.0 en el entorno de referencia | Interfaz de escritorio. En Windows usa Tcl/Tk incluido con tu instalación de Python. |
| openpyxl | 3.1.5 | Regenerar los CSV desde los Excel originales. |

La integración se verificó en Linux. En Windows, la comprobación inicial de Tkinter abre una ventana de diagnóstico. Para abrir la aplicación o probar las consultas no hace falta instalar paquetes con pip. Los módulos de Prolog que usa el proyecto vienen con SWI-Prolog.

## Instalar y abrir en Windows

1. Instala Python 3.12 con **Tcl/Tk** y el iniciador **py**. Instala también SWI-Prolog 9.2.9 o usa una instalación que incluya los módulos estándar de SWI-Prolog.
2. Clona el repositorio o descárgalo como ZIP y descomprímelo. En el Explorador, abre la carpeta donde está `app.py`, escribe `powershell` en la barra de dirección y pulsa Enter.
3. Comprueba las instalaciones y cierra la ventana de diagnóstico de Tkinter cuando aparezca.

   ```powershell
   py -3.12 --version
   py -3.12 -m tkinter
   swipl --version
   ```

   Si PowerShell no reconoce `swipl`, especifica la ruta donde lo instalaste. Por ejemplo:

   ```powershell
   $env:KORI_SWIPL = "C:\Program Files\swipl\bin\swipl.exe"
   & $env:KORI_SWIPL --version
   ```

   Si `py -3.12` no encuentra la versión 3.12 pero ya tienes otra instalación de Python compatible, usa `py -3 --version` para comprobar qué versión se ejecuta y verifica Tkinter con `py -3 -m tkinter`. En los demás comandos sustituye `py -3.12` por `py -3` según corresponda.

4. Abre la aplicación. Debe aparecer **Catálogo semántico KORI**.

   ```powershell
   py -3.12 app.py
   ```

En Linux usa `python3 app.py` con Tkinter instalado. En Windows el archivo de aprendizaje queda en `%LOCALAPPDATA%\KORI_PD1\conocimiento.db` y en Linux en `~/.local/share/KORI_PD1/conocimiento.db`.

- [SWI-Prolog](https://www.swi-prolog.org/download/stable)
- [Python](https://www.python.org/downloads/)

## Consultas y demostración del aprendizaje

1. Elige **Columnas que se pueden sumar** y el dataset **Defunciones generales por provincia**. Deben salir `defunciones` y `poblacion_referencia`. En **Operación recomendada**, consulta `tasa_mortalidad`. Selecciona su fila para ver la recomendación y la descripción que explica cómo recalcular la tasa con conteos y denominadores.
2. Elige **Niveles superiores** y escribe `cantón`. Deben aparecer `provincia` y `pais`. Consulta **Niveles inferiores** con `país` para recorrer la relación en sentido inverso.
3. Elige **Dimensiones compartidas** y compara **Población cantonal de Azuay** con **Nacidos vivos de Azuay**. Espera `anio`, `canton`, `provincia` y `sexo`. Las categorías compatibles corresponden a la misma clase de dimensión. Cada fuente tiene sus propias definiciones y unidad de observación, por lo que este resultado por sí solo no valida una unión de registros.
4. En **Clasificar una lista de columnas**, para **Población cantonal de Azuay**, escribe `habitantes, unidad_poblacion, provincia`. El resultado inicial marca `unidad_poblacion` como desconocida.
5. Selecciona la fila desconocida y abre **Registrar columna**. El formulario carga el nombre de la columna seleccionada. Para el mismo dataset registra `unidad_poblacion` con rol `atributo`, tipo `texto`, agregación `ninguna` y descripción «Número de personas». Se trata de un metadato de demostración que añade el usuario al catálogo local.
6. Cierra la ventana, ejecuta otra vez `py -3.12 app.py` y repite la consulta de la lista. Ahora `unidad_poblacion` aparece con origen `aprendida`. Después ejecuta la consulta **Atributos** sobre el mismo dataset. Comprueba que la nueva columna figure con origen `aprendida` y que también aparezcan los atributos del catálogo inicial. Cada solicitud abre un proceso de Prolog nuevo y lo aprendido se recupera del diario. Si ya se registró esa columna con anterioridad, usa otro nombre de demostración.

Para ver las alternativas con backtracking, abre la consola de Prolog con `swipl` desde esta misma carpeta. Si configuraste una ruta manual, usa `& $env:KORI_SWIPL`. Escribe cada consulta después del indicador `?-`.

```prolog
?- consult('prolog/modelo.pl').
?- jerarquia(canton, Nivel).
?- jerarquia(Nivel, pais).
?- se_puede_sumar(defunciones, Columna).
```

Pulsa `;` cuando SWI-Prolog ofrezca buscar otra solución. En modo declarativo, `jerarquia/2` expresa que existe una cadena de niveles de un concepto a otro. Operacionalmente, en cada paso Prolog unifica un arco, comprueba si el siguiente nivel ya se visitó y vuelve a probar alternativas mediante backtracking. `clasificar_lista/3` usa la lista vacía como caso base y procesa la cabeza antes de recorrer la cola. La API usa `setof/3` para obtener los conceptos compartidos sin duplicados.

## Datos y extracción

Los CSV en `datos/` son las tres tablas analizadas. Los libros originales se consultaron el 30 de noviembre de 2026. El repositorio incluye los tres CSV procesados. Para reproducirlos, el script descarga los Excel oficiales en `datos/originales/` como `pob.xlsx`, `nac.xlsx` y `def.xlsx` y comprueba sus huellas. El script registra sus enlaces directos y verifica sus hashes antes de extraer los datos. Si el campus exige separar un Excel por tamaño, incluyan en esta sección su enlace de OneDrive o Google Drive, con acceso para el docente, y colóquenlo en la ruta indicada al reproducir el experimento.

| Archivo | Tabulado oficial y alcance | Filas |
|---|---|---:|
| `poblacion.csv` | Estimaciones y Proyecciones de Población, revisión 2024, hoja 3.2. Cantones de Azuay en 2022–2024 por grupo de edad y sexo. Incluye estimaciones para 2022 y proyecciones para 2023 y 2024 según el libro. | 1890 |
| `nacimientos.csv` | Anuario de Nacidos Vivos y Defunciones Fetales 2024, cuadro 3.1.3. Nacidos vivos oportunos según sexo y cantón de residencia de la madre en Azuay. | 30 |
| `defunciones.csv` | Anuario de Defunciones Generales 2024, serie 1.2.1. Conteo, población de referencia y tasa por mil habitantes por provincia entre 2008 y 2024. | 408 |

Los códigos geográficos de población se conservan como texto. Se excluyen los subtotales geográficos y las categorías de total en edad y sexo. Los encabezados del catálogo coinciden con los CSV incluidos. Cuando un encabezado del libro corresponde a una fila de títulos, una sección o una nota, el script lo convierte en una columna explícita del CSV. Las medidas de población se suman entre grupos disjuntos en el mismo año. Para combinar tasas provinciales se debe recalcular la tasa con los conteos y denominadores correspondientes.

- [Estimaciones y Proyecciones de Población](https://www.ecuadorencifras.gob.ec/proyecciones-poblacionales/)
- [Nacidos Vivos y Defunciones Fetales 2024](https://www.ecuadorencifras.gob.ec/nacidos-vivos-y-defunciones-fetales-2024/)
- [Defunciones Generales](https://www.ecuadorencifras.gob.ec/defunciones-generales/)
- [Vocabulario RDF Data Cube del W3C](https://www.w3.org/TR/vocab-data-cube/)

Los libros originales provienen de estos enlaces directos del INEC. Si ya los descargaste, guárdalos con los nombres indicados.

- [pob.xlsx](https://www.ecuadorencifras.gob.ec/documentos/web-inec/Poblacion_y_Demografia/Proyecciones_Poblacionales/censo_2022/revision_2024_areas/Tabulados_Estimacion_Proyeccion_v2.xlsx)
- [nac.xlsx](https://www.ecuadorencifras.gob.ec/documentos/web-inec/Poblacion_y_Demografia/Nacimientos_Defunciones/2024/Tabulados_series_historicas_ENV_EDF_2024_vf.xlsx)
- [def.xlsx](https://www.ecuadorencifras.gob.ec/documentos/web-inec/Poblacion_y_Demografia/Defunciones_Generales/2024/Tabulados_y_series_EDG_2024_VF.xlsx)

Para reconstruir los CSV con los libros oficiales, ejecuta estos comandos desde la carpeta del proyecto. La salida se escribe en una carpeta independiente para poder compararla con los CSV incluidos.

```powershell
py -3.12 -m pip install openpyxl==3.1.5
py -3.12 datos/preparar.py --salida datos_reconstruidos
```

## Ejecutar las pruebas

Abre PowerShell en la carpeta donde está `app.py` y ejecuta estos comandos.

```powershell
py -3.12 pruebas/verificar.py
$prolog = if ($env:KORI_SWIPL) { $env:KORI_SWIPL } else { 'swipl' }
& $prolog -q -f none -s prolog/experimento.pl -- pruebas/esperado_suma.csv |
    Set-Content -Encoding UTF8 resultados_locales.csv
$filas = Import-Csv resultados_locales.csv
"Casos: $($filas.Count)"
"Aciertos del modelo: $(($filas | Where-Object { $_.modelo -eq $_.esperado }).Count)"
"Aciertos de la línea base: $(($filas | Where-Object { $_.linea_base -eq $_.esperado }).Count)"
Compare-Object (Import-Csv pruebas/resultados_suma.csv) $filas -Property dataset,columna,esperado,modelo,linea_base,justificacion
```

Se esperan seis pruebas aprobadas y las cifras 21 casos, 21 aciertos del modelo y 17 de la línea base. El último comando queda sin salida si ambos CSV coinciden.

Las pruebas comprueban que los encabezados y el número de filas coincidan, las consultas por rol, la jerarquía en ambos sentidos, la comparación entre datasets, el aprendizaje después de reiniciar y el rechazo de registros inválidos. Usan un diario temporal, separado del de la aplicación. En `pruebas/conocimiento_demo.db` se incluye un diario de ejemplo generado durante la verificación, junto con la salida de Prolog en `pruebas/evidencia_aprendizaje.json`. Sirven para revisar la evidencia de persistencia y no se precargan en la interfaz.

El experimento compara la regla semántica de Prolog con la línea base «admitir suma para toda columna numérica». `pruebas/esperado_suma.csv` registra una decisión esperada y una justificación por columna. `pruebas/resultados_suma.csv` contiene los resultados obtenidos.

| Método | Aciertos | Falsos positivos | Falsos negativos |
|---|---:|---:|---:|
| Modelo semántico | 21/21 | 0 | 0 |
| Línea base por tipo numérico | 17/21 | 4 | 0 |

Los falsos positivos de la línea base son tres columnas de año y la tasa de mortalidad. La evaluación cubre 21 columnas del catálogo inicial de estas tres tablas. Sus etiquetas fueron definidas a partir de los mismos tabulados usados para construir el catálogo, por lo que mide la coherencia en estos casos y no la capacidad de generalizar a datasets nuevos.

## Archivos principales

| Archivo | Función |
|---|---|
| `app.py` | Ventana Tkinter con doce consultas y un formulario de aprendizaje. |
| `cliente.py` | Comunicación con los procesos de SWI-Prolog. |
| `prolog/datos.pl` | Hechos iniciales de las tres fuentes y sus columnas. |
| `prolog/modelo.pl` | Reglas, recursividad y diario de aprendizaje. |
| `prolog/api.pl` | Punto de entrada JSON para la interfaz. |
| `prolog/experimento.pl` | Evaluación de la suma contra la línea base. |
| `figuras/arquitectura.pdf` y `figuras/arquitectura.tex` | Figura vectorial del artículo y su fuente TikZ. |
