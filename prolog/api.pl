:- encoding(utf8).
:- use_module(library(http/json)).
:- use_module(library(apply)).
:- use_module(library(readutil)).
:- use_module(library(lists)).
:- use_module(modelo).
:- initialization(main, main).

main :-
    current_prolog_flag(argv, [Diario]),
    set_stream(user_input, encoding(utf8)),
    set_stream(user_output, encoding(utf8)),
    catch((abrir(Diario), atender), Error, responder_error(Error)).

% Lee hasta EOF: el cliente envía exactamente una solicitud por proceso.
atender :-
    read_string(user_input, _, Entrada),
    atom_json_dict(Entrada, Solicitud, [value_string_as(atom)]),
    ( get_dict(accion, Solicitud, Accion), once(procesar(Accion, Solicitud, Respuesta)) ->
        json_write_dict(current_output, _{ok:true, datos:Respuesta})
    ; responder_error(error(kori('Solicitud inválida o incompleta.'), _))
    ),
    nl.

responder_error(Error) :-
    ( Error = error(kori(Mensaje), _) -> true ; message_to_string(Error, Mensaje) ),
    json_write_dict(current_output, _{ok:false, error:Mensaje}), nl.

procesar(datasets, _, Filas) :-
    findall(Fila, catalogo(_, Fila), Filas).
procesar(columnas, S, Filas) :-
    validar_dataset(S.dataset),
    findall(C, columna(S.dataset, C, _, _, _, _, _, _), Nombres),
    clasificar_lista(S.dataset, Nombres, Filas).
procesar(medidas, S, Filas) :- por_rol(S.dataset, medida, Filas).
procesar(dimensiones, S, Filas) :- por_rol(S.dataset, dimension, Filas).
procesar(atributos, S, Filas) :- por_rol(S.dataset, atributo, Filas).
procesar(sumables, S, Filas) :-
    validar_dataset(S.dataset),
    findall(C, se_puede_sumar(S.dataset, C), Nombres), clasificar_lista(S.dataset, Nombres, Filas).
procesar(operacion, S, [Fila]) :-
    validar_dataset(S.dataset),
    texto_clave(S.columna, Nombre),
    detalle_operacion(S.dataset, Nombre, Fila).
procesar(superiores, S, Filas) :-
    texto_clave(S.concepto, C),
    findall(N, jerarquia(C, N), Niveles),
    sin_duplicados(concepto, Niveles, Filas).
procesar(inferiores, S, Filas) :-
    texto_clave(S.concepto, C),
    findall(N, jerarquia(N, C), Niveles),
    sin_duplicados(concepto, Niveles, Filas).
procesar(compartidas, S, Filas) :-
    validar_dataset(S.dataset),
    validar_dataset(S.segundo),
    ( setof(C, dimension_compartida(S.dataset, S.segundo, C), Conceptos) ->
        sin_duplicados(concepto, Conceptos, Filas)
    ; Filas = []
    ).
procesar(clasificar, S, Filas) :-
    validar_dataset(S.dataset),
    split_string(S.columnas, ",", "", Nombres),
    maplist(texto_clave, Nombres, Claves),
    clasificar_lista(S.dataset, Claves, Filas).
procesar(aprendidas, S, Filas) :-
    validar_dataset(S.dataset),
    findall(C, columna(S.dataset, C, _, _, _, _, _, aprendida), Nombres),
    clasificar_lista(S.dataset, Nombres, Filas).
procesar(opciones, _, Opciones) :-
    opciones_aprendizaje(Opciones).
procesar(aprender, S, Estado) :-
    texto_clave(S.columna, Columna),
    texto_clave(S.concepto, ConceptoEntrada),
    ( ConceptoEntrada == '' -> Concepto = sin_concepto ; Concepto = ConceptoEntrada ),
    normalize_space(atom(Descripcion), S.descripcion),
    aprender(S.dataset, Columna, S.rol, S.tipo, Concepto,
             S.agregacion, Descripcion, Estado).

validar_dataset(D) :-
    ( catalogo(D, _) -> true ; throw(error(kori('Dataset desconocido.'), _)) ).

por_rol(D, Rol, Filas) :-
    validar_dataset(D),
    columnas_por_rol(D, Rol, Nombres),
    clasificar_lista(D, Nombres, Filas).

texto_clave(Entrada, Clave) :-
    normalize_space(atom(Atom), Entrada),
    downcase_atom(Atom, Minusculas),
    atom_chars(Minusculas, Letras),
    maplist(letra_clave, Letras, Limpias),
    atom_chars(Normalizada, Limpias),
    atomic_list_concat(Partes, ' ', Normalizada),
    atomic_list_concat(Partes, '_', Clave).

letra_clave(Original, Base) :-
    ( memberchk(Original-Equivalente, [á-a, é-e, í-i, ó-o, ú-u, ü-u]) ->
        Base = Equivalente
    ; Base = Original
    ).

sin_duplicados(Clave, Valores, Filas) :-
    list_to_set(Valores, Unicos),
    maplist(fila(Clave), Unicos, Filas).

fila(Clave, Valor, Fila) :-
    dict_create(Fila, fila, [Clave-Valor]).

% Añade a la recomendación el rol, el tipo, la descripción y, si existe,
% la agregación declarada. Las columnas desconocidas conservan su estado.
detalle_operacion(Dataset, Nombre, Fila) :-
    operacion(Dataset, Nombre, Estado, Recomendacion),
    clasificar_lista(Dataset, [Nombre], [Detalle]),
    put_dict(_{estado:Estado, recomendacion:Recomendacion}, Detalle, Fila).
