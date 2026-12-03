"""Interfaz de escritorio del catálogo semántico KORI PD1."""
import tkinter as tk
from tkinter import font, messagebox, ttk

from cliente import ClienteProlog, ErrorKori

CONSULTAS = {
    "Datasets y fuentes": ("datasets", ()),
    "Todas las columnas": ("columnas", ("dataset",)),
    "Medidas": ("medidas", ("dataset",)),
    "Dimensiones": ("dimensiones", ("dataset",)),
    "Atributos": ("atributos", ("dataset",)),
    "Columnas que se pueden sumar": ("sumables", ("dataset",)),
    "Operación recomendada": ("operacion", ("dataset", "columna")),
    "Niveles superiores": ("superiores", ("concepto",)),
    "Niveles inferiores": ("inferiores", ("concepto",)),
    "Dimensiones compartidas": ("compartidas", ("dataset", "segundo")),
    "Clasificar una lista de columnas": ("clasificar", ("dataset", "columnas")),
    "Columnas aprendidas": ("aprendidas", ("dataset",)),
}

ETIQUETAS = {
    "dataset": "Dataset", "segundo": "Segundo dataset", "columna": "Columna",
    "columnas": "Columnas (separadas por comas)", "concepto": "Concepto (ej. canton)",
    "institucion": "Institución", "descripcion": "Descripción", "agregacion": "Agregación",
    "url": "Enlace de la fuente", "grano": "Unidad de observación",
}


FONDO = "#eef2f5"
BLANCO = "#ffffff"
TEXTO = "#243247"
TEXTO_SECUNDARIO = "#52647a"
BORDE = "#ccd7e1"
AZUL = "#2c5477"
AZUL_OSCURO = "#223b50"


def configurar_estilo(raiz):
    raiz.configure(background=FONDO)
    estilo = ttk.Style(raiz)
    estilo.theme_use("clam")
    familia = font.nametofont("TkDefaultFont", root=raiz).actual("family")
    estilo.configure(".", background=FONDO, foreground=TEXTO)
    estilo.configure("Encabezado.TFrame", background=AZUL_OSCURO)
    estilo.configure("Titulo.TLabel", background=AZUL_OSCURO, foreground=BLANCO,
                     font=(familia, 18, "bold"))
    estilo.configure("Panel.TFrame", background=BLANCO, bordercolor=BORDE,
                     borderwidth=1, relief="solid")
    estilo.configure("Interior.TFrame", background=BLANCO)
    estilo.configure("Campo.TLabel", background=BLANCO, foreground=TEXTO)
    estilo.configure("Seccion.TLabel", foreground=AZUL_OSCURO,
                     font=(familia, 10, "bold"))
    estilo.configure("Estado.TLabel", foreground=TEXTO_SECUNDARIO)
    estilo.configure("TEntry", fieldbackground=BLANCO, padding=4)
    estilo.configure("TCombobox", padding=4, fieldbackground=BLANCO)
    estilo.map("TCombobox", fieldbackground=[("readonly", BLANCO)])

    estilo.configure("TButton", padding=(12, 6), background="#e5edf3",
                     bordercolor=BORDE, relief="flat")
    estilo.map("TButton", background=[("pressed", "#cddce9"), ("active", "#d7e4ee")])
    estilo.configure("Principal.TButton", background=AZUL, foreground=BLANCO,
                     bordercolor=AZUL)
    estilo.map("Principal.TButton", background=[("pressed", AZUL_OSCURO), ("active", "#35668e")],
               foreground=[("!disabled", BLANCO)])

    estilo.configure("Treeview", background=BLANCO, fieldbackground=BLANCO,
                     foreground=TEXTO, rowheight=27, bordercolor=BORDE)
    estilo.configure("Treeview.Heading", background="#dfe8f0", foreground=AZUL_OSCURO,
                     padding=(7, 6), font=(familia, 10, "bold"), relief="flat")
    estilo.map("Treeview", background=[("selected", AZUL)], foreground=[("selected", BLANCO)])


class Aplicacion:
    def __init__(self, raiz, cliente):
        self.raiz = raiz
        self.cliente = cliente
        catalogo = cliente.pedir("datasets")
        self.datasets = {fila["titulo"]: fila["id"] for fila in catalogo}
        self.opciones = cliente.pedir("opciones")
        self.accion = tk.StringVar(value="Todas las columnas")
        self.estado = tk.StringVar()
        self.campos = {}
        self.filas = []
        self.dataset_resultado = None
        raiz.title("KORI PD1 · Catálogo semántico")
        raiz.geometry("1040x640")
        raiz.minsize(740, 480)
        configurar_estilo(raiz)

        encabezado = ttk.Frame(raiz, style="Encabezado.TFrame", padding=(20, 14))
        encabezado.pack(fill="x")
        ttk.Label(encabezado, text="Catálogo semántico KORI", style="Titulo.TLabel").pack(anchor="w")

        panel = ttk.Frame(raiz, padding=(20, 16, 20, 12))
        panel.pack(fill="both", expand=True)
        ttk.Label(panel, textvariable=self.estado, style="Estado.TLabel").pack(side="bottom", anchor="w")
        filtros = ttk.Frame(panel, style="Panel.TFrame", padding=12)
        filtros.pack(fill="x", pady=(0, 12))
        barra = ttk.Frame(filtros, style="Interior.TFrame")
        barra.pack(fill="x")
        ttk.Label(barra, text="Consulta", style="Campo.TLabel").pack(side="left", padx=(0, 8))
        selector = ttk.Combobox(barra, textvariable=self.accion, state="readonly",
                                values=list(CONSULTAS), width=33)
        selector.pack(side="left")
        selector.bind("<<ComboboxSelected>>", self.cambiar_consulta)
        ttk.Button(barra, text="Registrar columna", command=self.abrir_aprendizaje).pack(side="right")
        ttk.Button(barra, text="Consultar", style="Principal.TButton",
                   command=self.consultar).pack(side="right", padx=(8, 10))

        self.formulario = ttk.Frame(filtros, style="Interior.TFrame")
        self.formulario.pack(fill="x")
        pie = ttk.Frame(panel)
        pie.pack(side="bottom", fill="x")
        ttk.Label(pie, text="Detalle de la selección", style="Seccion.TLabel").pack(anchor="w", pady=(10, 4))
        panel_detalle = ttk.Frame(pie, style="Panel.TFrame", padding=(1, 1))
        panel_detalle.pack(fill="x", pady=(0, 6))
        self.detalle = tk.Text(panel_detalle, height=3, wrap="word", state="disabled",
                               background=BLANCO, foreground=TEXTO, font="TkDefaultFont",
                               borderwidth=0, highlightthickness=0, padx=10, pady=7)
        self.detalle.pack(side="left", fill="x", expand=True)
        barra_detalle = ttk.Scrollbar(panel_detalle, orient="vertical", command=self.detalle.yview)
        barra_detalle.pack(side="right", fill="y")
        self.detalle.configure(yscrollcommand=barra_detalle.set)
        resultados = ttk.Frame(panel, style="Panel.TFrame")
        resultados.pack(fill="both", expand=True)
        resultados.rowconfigure(0, weight=1)
        resultados.columnconfigure(0, weight=1)
        self.tabla = ttk.Treeview(resultados, show="headings", selectmode="browse")
        self.tabla.grid(row=0, column=0, sticky="nsew")
        vertical = ttk.Scrollbar(resultados, orient="vertical", command=self.tabla.yview)
        horizontal = ttk.Scrollbar(resultados, orient="horizontal", command=self.tabla.xview)
        vertical.grid(row=0, column=1, sticky="ns")
        horizontal.grid(row=1, column=0, sticky="ew")
        self.tabla.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)
        self.tabla.tag_configure("par", background=BLANCO)
        self.tabla.tag_configure("impar", background="#f2f6fa")
        self.tabla.bind("<<TreeviewSelect>>", self.mostrar_detalle)
        raiz.bind("<Return>", lambda _: self.consultar())
        self.cambiar_consulta()
        self.consultar()

    def cambiar_consulta(self, _evento=None):
        anteriores = {nombre: var.get() for nombre, var in self.campos.items()}
        for control in self.formulario.winfo_children():
            control.destroy()
        self.campos = {}
        for i, campo in enumerate(CONSULTAS[self.accion.get()][1]):
            ttk.Label(self.formulario, text=ETIQUETAS[campo], style="Campo.TLabel").grid(
                row=0, column=i, sticky="w", padx=(0, 12), pady=(9, 4))
            valor = tk.StringVar(value=anteriores.get(campo, ""))
            self.campos[campo] = valor
            if campo in ("dataset", "segundo"):
                opciones = list(self.datasets)
                control = ttk.Combobox(self.formulario, textvariable=valor,
                                        state="readonly", values=opciones, width=34)
                if not valor.get():
                    control.current(1 if campo == "segundo" else 0)
            else:
                control = ttk.Entry(self.formulario, textvariable=valor, width=36)
            control.grid(row=1, column=i, sticky="ew", padx=(0, 12))
            self.formulario.columnconfigure(i, weight=1)

    def consultar(self):
        accion, _ = CONSULTAS[self.accion.get()]
        campos = {nombre: valor.get() for nombre, valor in self.campos.items()}
        for clave in ("dataset", "segundo"):
            if clave in campos:
                campos[clave] = self.datasets[campos[clave]]
        if any(not valor.strip() for valor in campos.values()):
            self.estado.set("Completa los campos de la consulta.")
            return
        try:
            filas = self.cliente.pedir(accion, **campos)
            self.dataset_resultado = campos.get("dataset")
            self.mostrar(filas)
        except ErrorKori as error:
            messagebox.showerror("Consulta", str(error), parent=self.raiz)

    def mostrar(self, filas):
        self.filas = filas
        self.tabla.delete(*self.tabla.get_children())
        orden = ("id", "titulo", "institucion", "grano", "url", "columna", "rol", "tipo",
                 "concepto", "agregacion", "origen", "estado", "recomendacion", "descripcion")
        claves = [clave for clave in orden if any(clave in fila for fila in filas)]
        self.tabla.configure(columns=claves)
        anchos = {
            "columna": 180, "titulo": 240, "rol": 95, "tipo": 90, "concepto": 128,
            "agregacion": 105, "origen": 87, "grano": 300, "url": 280,
            "recomendacion": 300, "descripcion": 300,
        }
        for clave in claves:
            titulo = "Concepto" if clave == "concepto" else ETIQUETAS.get(clave, clave.capitalize())
            self.tabla.heading(clave, text=titulo, anchor="w")
            self.tabla.column(clave, width=anchos.get(clave, 120), minwidth=85,
                              stretch=(clave == claves[-1]))
        for i, fila in enumerate(filas):
            etiqueta = "par" if i % 2 == 0 else "impar"
            self.tabla.insert("", "end", iid=str(i), tags=(etiqueta,),
                              values=[fila.get(clave, "") for clave in claves])
        self.actualizar_detalle("")
        estado = f"{len(filas)} resultado(s)" if filas else "La consulta no encontró resultados."
        if any(fila.get("origen") == "desconocida" for fila in filas):
            estado += " Selecciona una columna desconocida y pulsa Registrar columna."
        self.estado.set(estado)

    def mostrar_detalle(self, _evento=None):
        seleccion = self.tabla.selection()
        if seleccion:
            fila = self.filas[int(seleccion[0])]
            primeras = ("recomendacion", "descripcion")
            orden = [clave for clave in primeras if clave in fila]
            orden.extend(clave for clave in fila if clave not in primeras)
            self.actualizar_detalle("\n".join(f"{ETIQUETAS.get(k, k.capitalize())} — {fila[k]}"
                                             for k in orden))

    def actualizar_detalle(self, texto):
        self.detalle.configure(state="normal")
        self.detalle.delete("1.0", "end")
        self.detalle.insert("1.0", texto)
        self.detalle.configure(state="disabled")

    def abrir_aprendizaje(self):
        dialogo = tk.Toplevel(self.raiz)
        dialogo.title("Registrar metadatos de una columna")
        dialogo.transient(self.raiz)
        dialogo.configure(background=FONDO)
        dialogo.grab_set()
        panel = ttk.Frame(dialogo, padding=18)
        panel.pack(fill="both", expand=True)
        variables = {}
        seleccion = self.campos.get("dataset")
        campo_columna = self.campos.get("columna")
        nombre = campo_columna.get() if campo_columna else ""
        seleccion_fila = self.tabla.selection()
        if seleccion and seleccion_fila and self.datasets.get(seleccion.get()) == self.dataset_resultado:
            fila = self.filas[int(seleccion_fila[0])]
            if fila.get("origen") == "desconocida":
                nombre = fila["columna"]
        opciones = [
            ("dataset", list(self.datasets), seleccion.get() if seleccion else next(iter(self.datasets))),
            ("columna", None, nombre),
            ("rol", self.opciones["roles"], "dimension"),
            ("tipo", self.opciones["tipos"], "texto"),
            ("concepto", None, ""),
            ("agregacion", self.opciones["agregaciones"], "ninguna"),
            ("descripcion", None, ""),
        ]
        for i, (campo, valores, inicial) in enumerate(opciones):
            etiqueta = "Concepto equivalente (opcional)" if campo == "concepto" else ETIQUETAS.get(campo, campo.capitalize())
            ttk.Label(panel, text=etiqueta).grid(row=i, column=0, sticky="w", padx=(0, 12), pady=4)
            valor = tk.StringVar(value=inicial)
            variables[campo] = valor
            if valores:
                control = ttk.Combobox(panel, textvariable=valor, state="readonly", values=valores, width=44)
            else:
                control = ttk.Entry(panel, textvariable=valor, width=46)
            control.grid(row=i, column=1, sticky="ew", pady=4)

        def guardar():
            campos = {clave: valor.get() for clave, valor in variables.items()}
            seleccionado = campos["dataset"]
            campos["dataset"] = self.datasets[seleccionado]
            try:
                resultado = self.cliente.pedir("aprender", **campos)
            except ErrorKori as error:
                messagebox.showerror("Aprendizaje", str(error), parent=dialogo)
                return
            dialogo.destroy()
            self.accion.set("Columnas aprendidas")
            self.cambiar_consulta()
            self.campos["dataset"].set(seleccionado)
            self.consultar()
            self.estado.set("Columna guardada." if resultado == "guardada" else "La columna ya estaba registrada.")

        ttk.Button(panel, text="Guardar", style="Principal.TButton", command=guardar).grid(
            row=len(opciones), column=1, sticky="e", pady=(10, 0))
        dialogo.bind("<Escape>", lambda _: dialogo.destroy())
        def guardar_con_enter(_evento):
            guardar()
            return "break"

        dialogo.bind("<Return>", guardar_con_enter)


def main():
    raiz = tk.Tk()
    try:
        Aplicacion(raiz, ClienteProlog())
    except ErrorKori as error:
        raiz.withdraw()
        messagebox.showerror("KORI PD1", str(error), parent=raiz)
        raiz.destroy()
        return
    raiz.mainloop()


if __name__ == "__main__":
    main()
