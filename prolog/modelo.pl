:- encoding(utf8).
:- module(modelo, [
    abrir/1, catalogo/2, columna/8, columnas_por_rol/3,
    se_puede_sumar/2, nivel_superior/2, jerarquia/2,
    dimension_compartida/3, clasificar_lista/3, operacion/4,
    opciones_aprendizaje/1, aprender/8, linea_base_suma/3
]).

:- use_module(library(error)).
:- use_module(library(apply)).
:- use_module(library(lists)).
:- use_module(library(persistency)).
:- use_module(datos).

% Los hechos aprendidos viven en un diario local de SWI-Prolog.
:- persistent aprendida(dataset:atom, nombre:atom, rol:atom, tipo:atom,
                         concepto:atom, agregacion:atom, descripcion:atom).

abrir(Archivo) :-
    db_attach(Archivo, [sync(close)]).

columna(Dataset, Nombre, Rol, Tipo, Concepto, Agregacion, Descripcion, fuente) :-
    columna_inicial(Dataset, Nombre, Rol, Tipo, Concepto, Agregacion, Descripcion).
columna(Dataset, Nombre, Rol, Tipo, Concepto, Agregacion, Descripcion, aprendida) :-
    aprendida(Dataset, Nombre, Rol, Tipo, Concepto, Agregacion, Descripcion).

catalogo(Dataset, Detalle) :-
    dataset(Dataset, Titulo, Institucion, URL, Grano),
    Detalle = _{id:Dataset, titulo:Titulo, institucion:Institucion, url:URL, grano:Grano}.

columnas_por_rol(Dataset, Rol, Nombres) :-
    findall(Nombre, columna(Dataset, Nombre, Rol, _, _, _, _, _), Lista),
    sort(Lista, Nombres).

numerico(entero).
numerico(decimal).

% La elegibilidad para SUM expresa compatibilidad con el significado de la
% medida. Debe respetarse el grano y evitar cruces de periodos o subtotales.
se_puede_sumar(Dataset, Nombre) :-
    columna(Dataset, Nombre, medida, Tipo, _, suma, _, _),
    numerico(Tipo).

operacion(Dataset, Nombre, recomendado, Sugerencia) :-
    columna(Dataset, Nombre, Rol, _, _, Agregacion, _, _),
    recomendacion(Rol, Agregacion, Sugerencia).
operacion(Dataset, Nombre, desconocido, 'No hay metadatos para esa columna.') :-
    \+ columna(Dataset, Nombre, _, _, _, _, _, _).

recomendacion(medida, suma, 'SUM dentro del grano compatible, sin duplicados ni subtotales.').
recomendacion(medida, promedio, 'AVG si la población y la unidad son comparables.').
recomendacion(medida, ninguna, 'Consultar el valor sin agregarlo.').
recomendacion(dimension, ninguna, 'Agrupar o filtrar por los valores de la dimensión.').
recomendacion(atributo, ninguna, 'Usar como metadato al interpretar la observación.').

nivel_superior(parroquia, canton).
nivel_superior(canton, provincia).
nivel_superior(provincia, pais).
nivel_superior(mes, anio).

% Caso base: un arco directo. Paso: continuar desde el siguiente nivel.
% Visitados limita la búsqueda incluso si se añade un ciclo al modelo.
jerarquia(Inferior, Superior) :-
    jerarquia_desde(Inferior, Superior, [Inferior]).

jerarquia_desde(Inferior, Superior, Visitados) :-
    nivel_superior(Inferior, Superior),
    \+ memberchk(Superior, Visitados).
jerarquia_desde(Inferior, Superior, Visitados) :-
    nivel_superior(Inferior, Intermedio),
    \+ memberchk(Intermedio, Visitados),
    jerarquia_desde(Intermedio, Superior, [Intermedio|Visitados]).

% El concepto permite comparar columnas con encabezados distintos.
dimension_compartida(A, B, Concepto) :-
    columna(A, _, dimension, _, Concepto, _, _, _),
    Concepto \== sin_concepto,
    columna(B, _, dimension, _, Concepto, _, _, _).

% Caso base: no quedan columnas. Paso: describir la cabeza y recorrer la cola.
clasificar_lista(_, [], []).
clasificar_lista(Dataset, [Nombre|Resto], [Detalle|Detalles]) :-
    clasificar_columna(Dataset, Nombre, Detalle),
    clasificar_lista(Dataset, Resto, Detalles).

clasificar_columna(Dataset, Nombre, Detalle) :-
    columna(Dataset, Nombre, Rol, Tipo, Concepto, Agregacion, Descripcion, Origen),
    Detalle = _{columna:Nombre, rol:Rol, tipo:Tipo, concepto:Concepto,
                agregacion:Agregacion, descripcion:Descripcion, origen:Origen}.
clasificar_columna(Dataset, Nombre, _{columna:Nombre, origen:desconocida}) :-
    \+ columna(Dataset, Nombre, _, _, _, _, _, _).

% Heurística de comparación: cualquier columna numérica admitiría SUM.
linea_base_suma(Dataset, Nombre, true) :-
    columna(Dataset, Nombre, _, Tipo, _, _, _, _),
    numerico(Tipo).
linea_base_suma(Dataset, Nombre, false) :-
    columna(Dataset, Nombre, _, Tipo, _, _, _, _),
    \+ numerico(Tipo).

rol_valido(dimension).
rol_valido(medida).
rol_valido(atributo).
tipo_valido(texto).
tipo_valido(entero).
tipo_valido(decimal).
tipo_valido(fecha).
agregacion_valida(_, _, ninguna).
agregacion_valida(medida, Tipo, suma) :- numerico(Tipo).
agregacion_valida(medida, Tipo, promedio) :- numerico(Tipo).

opciones_aprendizaje(Opciones) :-
    findall(R, rol_valido(R), Roles),
    findall(T, tipo_valido(T), Tipos),
    Opciones = _{roles:Roles, tipos:Tipos, agregaciones:[ninguna,suma,promedio]}.

aprender(Dataset, Nombre, Rol, Tipo, Concepto, Agregacion, Descripcion, Estado) :-
    maplist(must_be(atom), [Dataset, Nombre, Rol, Tipo, Concepto, Agregacion, Descripcion]),
    ( catalogo(Dataset, _) -> true ; error_usuario('Dataset desconocido.') ),
    ( Nombre == '' -> error_usuario('Escriba el nombre de la columna.') ; true ),
    ( Descripcion == '' -> error_usuario('Escriba una descripción.') ; true ),
    ( rol_valido(Rol), tipo_valido(Tipo) -> true ; error_usuario('Rol o tipo desconocido.') ),
    ( agregacion_valida(Rol, Tipo, Agregacion) ->
        true
    ; error_usuario('La agregación solo se admite en medidas numéricas.')
    ),
    ( columna_inicial(Dataset, Nombre, _, _, _, _, _) ->
        error_usuario('La columna pertenece al catálogo original.')
    ; aprendida(Dataset, Nombre, R, T, C, A, Des) ->
        ( [Rol,Tipo,Concepto,Agregacion,Descripcion] == [R,T,C,A,Des] ->
            Estado = existente
        ; error_usuario('Ya existe una descripción aprendida para esa columna.')
        )
    ; assert_aprendida(Dataset, Nombre, Rol, Tipo, Concepto, Agregacion, Descripcion),
      Estado = guardada
    ).

error_usuario(Mensaje) :-
    throw(error(kori(Mensaje), _)).
