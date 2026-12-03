:- encoding(utf8).
:- use_module(library(csv)).
:- use_module(library(apply)).
:- use_module(modelo).
:- initialization(main, main).

main :-
    current_prolog_flag(argv, [Casos]),
    csv_read_file(Casos, [_Cabecera|Etiquetas], [convert(false)]),
    maplist(evaluar, Etiquetas, Filas),
    csv_write_stream(current_output,
                     [row(dataset,columna,esperado,modelo,linea_base,justificacion)|Filas],
                     []).

evaluar(row(D,C,Esperado,Justificacion), row(D,C,Esperado,Modelo,Base,Justificacion)) :-
    once(linea_base_suma(D, C, Base)),
    ( se_puede_sumar(D, C) -> Modelo = true ; Modelo = false ).
