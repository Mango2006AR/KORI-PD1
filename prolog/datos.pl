:- encoding(utf8).
:- module(datos, [dataset/5, columna_inicial/7]).

% Cada archivo en datos/ es una proyección normalizada de un tabulado INEC.
% dato: columna_inicial(Dataset, Nombre, Rol, Tipo, Concepto, Agregación, Descripción).
% Concepto identifica el nivel o significado compartido por distintas columnas.
dataset(poblacion, 'Población cantonal de Azuay', 'INEC',
        'https://www.ecuadorencifras.gob.ec/proyecciones-poblacionales/',
        'Cantón de Azuay, año, grupo quinquenal y sexo; sin totales.').
dataset(nacimientos, 'Nacidos vivos de Azuay', 'INEC',
        'https://www.ecuadorencifras.gob.ec/nacidos-vivos-y-defunciones-fetales-2024/',
        'Cantón de residencia de la madre y sexo del nacido vivo; año 2024.').
dataset(defunciones, 'Defunciones generales por provincia', 'INEC',
        'https://www.ecuadorencifras.gob.ec/defunciones-generales/',
        'Provincia de residencia del fallecido y año de ocurrencia; sin subtotales.').

columna_inicial(poblacion, codigo_provincia, dimension, texto, provincia, ninguna,
               'Código de provincia conservado con su cero inicial.').
columna_inicial(poblacion, provincia, dimension, texto, provincia, ninguna,
               'Nombre de provincia. La extracción solo incluye Azuay.').
columna_inicial(poblacion, codigo_canton, dimension, texto, canton, ninguna,
               'Código de cantón conservado con su cero inicial.').
columna_inicial(poblacion, canton, dimension, texto, canton, ninguna,
               'Cantón al que corresponde la estimación o proyección.').
columna_inicial(poblacion, grupo_edad, dimension, texto, grupo_edad, ninguna,
               'Intervalo de edad publicado en la hoja 3.2.').
columna_inicial(poblacion, anio, dimension, entero, anio, ninguna,
               'Año de referencia de la población al 30 de junio.').
columna_inicial(poblacion, sexo, dimension, texto, sexo, ninguna,
               'Categoría Hombre o Mujer del tabulado.').
columna_inicial(poblacion, habitantes, medida, entero, poblacion, suma,
               'Se suma entre categorías excluyentes dentro de un mismo año.').
columna_inicial(poblacion, clase_cifra, atributo, texto, clase_cifra, ninguna,
               'Estimación o proyección según el encabezado del año en la fuente.').

columna_inicial(nacimientos, provincia_madre, dimension, texto, provincia, ninguna,
               'Provincia de residencia habitual de la madre.').
columna_inicial(nacimientos, canton_madre, dimension, texto, canton, ninguna,
               'Cantón de residencia habitual de la madre.').
columna_inicial(nacimientos, anio, dimension, entero, anio, ninguna,
               'Año de ocurrencia que figura en el cuadro.').
columna_inicial(nacimientos, sexo_nacido, dimension, texto, sexo, ninguna,
               'Sexo del nacido vivo en las categorías del tabulado.').
columna_inicial(nacimientos, nacidos_vivos, medida, entero, nacidos_vivos, suma,
               'Conteo de nacidos vivos registrados oportunamente.').
columna_inicial(nacimientos, estado_cifra, atributo, texto, estado_cifra, ninguna,
               'La marca p** en el cuadro indica que las cifras son provisionales.').

columna_inicial(defunciones, provincia_residencia, dimension, texto, provincia, ninguna,
               'Provincia de residencia habitual de la persona fallecida.').
columna_inicial(defunciones, anio_ocurrencia, dimension, entero, anio, ninguna,
               'Año al que se asignan las defunciones registradas en la serie t+1.').
columna_inicial(defunciones, defunciones, medida, entero, defunciones, suma,
               'Conteo de defunciones según el criterio temporal de la serie publicada.').
columna_inicial(defunciones, poblacion_referencia, medida, entero, poblacion, suma,
               'Denominador de población. Puede sumarse entre provincias del mismo año.').
columna_inicial(defunciones, tasa_mortalidad, medida, decimal, tasa_mortalidad, ninguna,
               'Tasa por mil habitantes. Para combinar provincias, recalcular con los conteos y denominadores.').
columna_inicial(defunciones, unidad_tasa, atributo, texto, unidad_tasa, ninguna,
               'Unidad indicada en la nota de la serie: defunciones por 1 000 habitantes.').
