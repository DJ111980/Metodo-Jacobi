import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os
import pandas as pd
import numpy as np

# --- VERIFICACIÓN TKSHEET ---
try:
    from tksheet import Sheet
except ImportError:
    print("Error: Instala tksheet (pip install tksheet)")
    sys.exit(1)

# PARCHE PARA TKSHEET
def _bind_all_restored(self, sequence=None, func=None, add=None):
    return tk.Widget.bind_all(self, sequence, func, add)
ctk.CTkBaseClass.bind_all = _bind_all_restored

# Ajuste rutas
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from Control.coordinador import Controlador

# --- COLORES ---
COLOR_FONDO_APP = "#f5f6fa"       
COLOR_PANEL     = "#ffffff"       
COLOR_ACENTO    = "#2980b9"       
COLOR_HOVER     = "#3498db"       
COLOR_ERROR     = "#c0392b"       
COLOR_TEXTO     = "#2d3436"       
COLOR_INPUT_BG  = "#ecf0f1"       
COLOR_GRID_TBL  = "#bdc3c7"
COLOR_TXT_TABLA = "#2c3e50"
COLOR_SELECCION = "#dff9fb"

class AplicacionJacobi(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("Jacobi Solver - Scientific Edition")
        self.geometry("1280x900") 
        self.minsize(1000, 750)
        ctk.set_appearance_mode("Light") 
        self.configure(fg_color=COLOR_FONDO_APP)
        
        self.controlador = Controlador()

        # Layout
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.panel_izq = ctk.CTkFrame(self, width=360, corner_radius=0, fg_color=COLOR_PANEL)
        self.panel_izq.grid(row=0, column=0, sticky="nsew")
        self.panel_izq.grid_propagate(False)

        self.panel_der = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.panel_der.grid(row=0, column=1, sticky="nsew")
        
        self.grid_widgets = {}
        self.sheet = None
        
        self.configurar_panel_derecho()
        self.crear_panel_izquierdo()

    def configurar_panel_derecho(self):
        self.panel_der.grid_columnconfigure(0, weight=1)
        self.panel_der.grid_rowconfigure(0, weight=1)
        self.panel_der.grid_rowconfigure(1, weight=0)

        # 1. Tabla con fuente más grande
        self.frame_tabla = tk.Frame(self.panel_der, bg=COLOR_FONDO_APP)
        self.frame_tabla.grid(row=0, column=0, sticky="nsew", padx=20, pady=(20, 10))
        
        self.sheet = Sheet(self.frame_tabla, 
                           headers=["Iter", "x_k", "y_k", "z_k", "x_k+1", "y_k+1", "z_k+1", "Error"],
                           empty_horizontal=0, empty_vertical=0, data=[[]])
        self.sheet.enable_bindings()
        self.sheet.grid(row=0, column=0, sticky="nsew")
        self.frame_tabla.grid_columnconfigure(0, weight=1)
        self.frame_tabla.grid_rowconfigure(0, weight=1)
        
        # AQUI CAMBIAMOS EL TAMAÑO DE LA FUENTE (12)
        self.sheet.set_options(
            font=("Consolas", 12, "normal"), 
            header_font=("Segoe UI", 12, "bold"),
            header_bg=COLOR_ACENTO, header_fg="white",
            table_grid_fg=COLOR_GRID_TBL,
            table_selected_rows_bg=COLOR_SELECCION,
            row_height=35 # Fila más alta para que quepa la fuente
        )
        self.frame_tabla.bind("<Configure>", self.autoajustar_columnas)

        # 2. Gráfica
        self.frame_graf = ctk.CTkFrame(self.panel_der, fg_color=COLOR_FONDO_APP, height=250) 
        self.frame_graf.grid(row=1, column=0, sticky="ew", padx=20, pady=(5, 20))
        self.frame_graf.grid_propagate(False)

    def crear_panel_izquierdo(self):
        ctk.CTkLabel(self.panel_izq, text="JACOBI SOLVER", font=("Segoe UI", 20, "bold"), text_color=COLOR_ACENTO).pack(pady=(20, 10))

        self.tabview = ctk.CTkTabview(self.panel_izq, fg_color="transparent")
        self.tabview.pack(fill="both", expand=True, padx=10, pady=5)
        
        self.tab_calc = self.tabview.add("Calculadora")
        self.tab_hist = self.tabview.add("Historial")

        self.construir_calculadora(self.tab_calc)
        self.construir_historial(self.tab_hist)

    def construir_calculadora(self, parent):
        self.entradas = {}
        filas, cols = ['1', '2', '3'], ['1', '2', '3']

        frame_grid = ctk.CTkFrame(parent, fg_color="transparent")
        frame_grid.pack(pady=10)

        ctk.CTkLabel(frame_grid, text="Matriz A", font=("Segoe UI", 12, "bold")).grid(row=0, column=0, columnspan=3)
        ctk.CTkLabel(frame_grid, text="Vector b", font=("Segoe UI", 12, "bold")).grid(row=0, column=3)

        for i, f in enumerate(filas):
            for j, c in enumerate(cols):
                k = f"a{f}{c}"
                # Placeholder visible
                entry = ctk.CTkEntry(frame_grid, width=55, justify="center", 
                                     placeholder_text=k, placeholder_text_color="#95a5a6",
                                     fg_color="white", border_color="#bdc3c7", text_color="black")
                entry.grid(row=i+1, column=j, padx=2, pady=2)
                self.entradas[k] = entry
                self.grid_widgets[(i, j)] = entry
                self.configurar_navegacion(entry, i, j)
            
            kb = f"b{f}"
            entry_b = ctk.CTkEntry(frame_grid, width=55, justify="center", 
                                   placeholder_text=kb, placeholder_text_color="#7f8c8d",
                                   fg_color="#dfe6e9", border_color="#b2bec3", text_color=COLOR_ACENTO)
            entry_b.grid(row=i+1, column=3, padx=(10, 2), pady=2)
            self.entradas[kb] = entry_b
            self.grid_widgets[(i, 3)] = entry_b
            self.configurar_navegacion(entry_b, i, 3)

        ctk.CTkLabel(parent, text="Configuración:", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=20, pady=(15, 0))
        
        self.entradas['tol'] = ctk.CTkEntry(parent, placeholder_text="Tol (0.001)", fg_color="white", text_color="black")
        self.entradas['tol'].pack(fill="x", padx=20, pady=5)
        self.entradas['tol'].insert(0, "0.001")

        self.entradas['max_iter'] = ctk.CTkEntry(parent, placeholder_text="Max Iter (50)", fg_color="white", text_color="black")
        self.entradas['max_iter'].pack(fill="x", padx=20, pady=5)
        self.entradas['max_iter'].insert(0, "50")

        ctk.CTkButton(parent, text="CALCULAR", fg_color=COLOR_ACENTO, hover_color="#3498db", command=self.calcular).pack(pady=15, padx=20, fill="x")
        ctk.CTkButton(parent, text="LIMPIAR", fg_color="transparent", border_width=1, border_color="#c0392b", text_color="#c0392b", hover_color="#fad3d3", command=self.limpiar_todo).pack(pady=0, padx=20, fill="x")

        ctk.CTkLabel(parent, text="Estado Matriz:", text_color="gray", font=("Arial", 10)).pack(pady=(20, 5))
        self.lbl_matriz_info = ctk.CTkLabel(parent, text="-", font=("Consolas", 11), text_color="#2c3e50")
        self.lbl_matriz_info.pack(pady=5)

    def construir_historial(self, parent):
        frame_tools = ctk.CTkFrame(parent, fg_color="transparent")
        frame_tools.pack(fill="x", pady=5)
        
        ctk.CTkButton(frame_tools, text="↻", width=40, command=self.cargar_lista_historial).pack(side="left", padx=5)
        ctk.CTkButton(frame_tools, text="Borrar Todo", width=80, fg_color=COLOR_ERROR, command=self.borrar_historial_completo).pack(side="right", padx=5)

        self.scroll_historial = ctk.CTkScrollableFrame(parent, label_text="Historial")
        self.scroll_historial.pack(fill="both", expand=True, padx=5, pady=5)
        self.cargar_lista_historial()

    def cargar_lista_historial(self):
        for widget in self.scroll_historial.winfo_children(): widget.destroy()
        datos = self.controlador.obtener_historial()
        
        if not datos:
            ctk.CTkLabel(self.scroll_historial, text="Vacío").pack(pady=20)
            return

        for item in datos:
            self.crear_item_historial(item)

    def crear_item_historial(self, item):
        # Frame de la tarjeta
        card = ctk.CTkFrame(self.scroll_historial, fg_color="white", border_width=1, border_color="#bdc3c7")
        card.pack(fill="x", pady=4, padx=2)

        # Encabezado (Fecha + Botón X)
        header = ctk.CTkFrame(card, fg_color="#f7f9f9", height=25, corner_radius=0)
        header.pack(fill="x")
        
        ctk.CTkLabel(header, text=item['fecha'], font=("Arial", 9, "bold"), text_color="#7f8c8d").pack(side="left", padx=5)
        
        # Botón X para eliminar individualmente
        btn_x = ctk.CTkButton(header, text="✕", width=25, height=20, 
                              fg_color="transparent", text_color="#e74c3c", hover_color="#fadbd8",
                              font=("Arial", 12, "bold"),
                              command=lambda id=item['id']: self.borrar_item_individual(id))
        btn_x.pack(side="right", padx=2)

        # Cuerpo (Previsualización de la Matriz)
        inp = item['inputs']
        # Construimos el string de la matriz para que se vea
        preview = "A = \n"
        for i in range(1, 4):
            row_str = f"[ {inp[f'a{i}1']}  {inp[f'a{i}2']}  {inp[f'a{i}3']} ]"
            preview += row_str + "\n"
        
        preview += f"b = [ {inp['b1']} {inp['b2']} {inp['b3']} ]"

        lbl_prev = ctk.CTkLabel(card, text=preview, font=("Consolas", 10), justify="left", text_color="#34495e")
        lbl_prev.pack(padx=10, pady=5, anchor="w")

        # Botón Restaurar
        btn_load = ctk.CTkButton(card, text="Cargar Resultados", height=25,
                                 fg_color=COLOR_INPUT_BG, text_color="black", hover_color=COLOR_SELECCION,
                                 command=lambda: self.restaurar_calculo(item))
        btn_load.pack(fill="x", padx=5, pady=(0, 5))

    def borrar_item_individual(self, id_item):
        self.controlador.borrar_item_historial(id_item)
        self.cargar_lista_historial() # Refrescar lista

    def restaurar_calculo(self, item):
        inputs = item['inputs']
        # Restaurar inputs
        for k, v in self.entradas.items():
            if k in inputs:
                v.delete(0, 'end')
                v.insert(0, str(inputs[k]))
        
        # Restaurar resultados
        datos_res = item['resultados']
        if datos_res.get('df'):
            df = pd.DataFrame(datos_res['df'])
            self.llenar_tabla(df)
            self.graficar(df)
        
        mat_final = np.array(datos_res['matriz_final']) if datos_res['matriz_final'] else None
        vec_final = np.array(datos_res['vector_final']) if datos_res['vector_final'] else None
        self.mostrar_matriz_usada(mat_final, vec_final)
        
        self.tabview.set("Calculadora")

    def borrar_historial_completo(self):
        self.controlador.borrar_historial()
        self.cargar_lista_historial()

    # --- POPUP DE ERROR ---
    def mostrar_error(self, mensaje):
        """Muestra una ventana emergente bonita con el error"""
        tk.messagebox.showerror("Error de Cálculo", mensaje)

    def calcular(self):
        datos = {}
        try:
            for k, v in self.entradas.items():
                val = v.get()
                if not val: 
                    # Si está vacío, lanzamos error para que no calcule cosas raras
                    self.mostrar_error(f"El campo {k} está vacío.")
                    return
                datos[k] = val
        except Exception: return

        # Llamada al controlador
        resp = self.controlador.procesar_solicitud(datos)
        
        if resp['exito']:
            self.mostrar_matriz_usada(resp['matriz_final'], resp['vector_final'])
            if resp['dataframe'] is not None:
                self.llenar_tabla(resp['dataframe']) 
                self.graficar(resp['dataframe'])
            self.cargar_lista_historial() 
        else:
            # AQUÍ MOSTRAMOS EL POPUP SI ALGO FALLA (ej: letra en vez de número)
            self.mostrar_error(resp['mensaje_texto'])
            self.sheet.set_sheet_data([])

    # ... (Resto de métodos iguales: graficar, llenar_tabla, autoajustar, limpiar) ...
    # (Incluyo los métodos auxiliares para que el código esté completo y no falle al copiar)

    def llenar_tabla(self, df):
        if self.sheet:
            data = []
            for _, row in df.iterrows():
                fila = [int(row["Iteración"])]
                for val in row[1:]:
                    val_float = float(val)
                    if abs(val_float) < 1e-4 and val_float != 0:
                        fila.append(f"{val_float:.4e}")
                    else:
                        fila.append(f"{val_float:.6f}")
                data.append(fila)
            self.sheet.set_sheet_data(data)
            
            self.frame_tabla.update_idletasks()
            class Evento: width = self.frame_tabla.winfo_width()
            self.autoajustar_columnas(Evento())

    def graficar(self, df):
        for w in self.frame_graf.winfo_children(): w.destroy()
        fig = Figure(figsize=(8, 2.5), dpi=100) 
        fig.patch.set_facecolor(COLOR_FONDO_APP)
        ax = fig.add_subplot(111)
        ax.set_facecolor(COLOR_FONDO_APP)
        try:
            col_x = "x_k+1" if "x_k+1" in df.columns else df.columns[4]
            col_y = "y_k+1" if "y_k+1" in df.columns else df.columns[5]
            col_z = "z_k+1" if "z_k+1" in df.columns else df.columns[6]
            col_it = "Iteración" if "Iteración" in df.columns else df.columns[0]
            ax.plot(df[col_it], df[col_x], 'o-', label='x', color='#2980b9', markersize=4)
            ax.plot(df[col_it], df[col_y], 's-', label='y', color='#e67e22', markersize=4)
            ax.plot(df[col_it], df[col_z], '^-', label='z', color='#27ae60', markersize=4)
            ax.legend(frameon=False, fontsize=8)
            ax.grid(True, linestyle=':', alpha=0.5)
        except: pass
        canvas = FigureCanvasTkAgg(fig, master=self.frame_graf)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

    def autoajustar_columnas(self, event):
        if self.sheet:
            try:
                w = event.width - 25
                cols = 8
                # Lógica proporcional
                w_iter = max(int(w * 0.08), 40)
                w_var = max(int(w * 0.12), 50)
                w_err = max(int(w * 0.20), 60)
                self.sheet.set_column_widths([w_iter, w_var, w_var, w_var, w_var, w_var, w_var, w_err])
                self.sheet.redraw()
            except: pass

    def limpiar_todo(self):
        for k, v in self.entradas.items():
            v.delete(0, 'end')
            if 'tol' in k: v.insert(0, "0.001")
            if 'max' in k: v.insert(0, "50")
        self.sheet.set_sheet_data([])
        for w in self.frame_graf.winfo_children(): w.destroy()
        self.lbl_matriz_info.configure(text="-")

    def mostrar_matriz_usada(self, A, b):
        if A is None: return
        txt = ""
        for i in range(len(A)):
            row = "  ".join([f"{val:6.2f}" for val in A[i]])
            txt += f"[ {row} | {b[i]:5.2f} ]\n"
        self.lbl_matriz_info.configure(text=txt)

    def configurar_navegacion(self, widget, fila, col):
        widget.bind("<Up>",    lambda e: self.enfocar_widget(fila - 1, col))
        widget.bind("<Down>",  lambda e: self.enfocar_widget(fila + 1, col))
        widget.bind("<Left>",  lambda e: self.enfocar_widget(fila, col - 1))
        widget.bind("<Right>", lambda e: self.enfocar_widget(fila, col + 1))
        widget.bind("<FocusIn>", lambda e: widget.select_range(0, "end"))
        widget.bind("<FocusIn>", lambda e, w=widget: w.configure(border_color=COLOR_ACENTO))
        widget.bind("<FocusOut>", lambda e, w=widget: w.configure(border_color="#bdc3c7"))

    def enfocar_widget(self, fila, col):
        target = self.grid_widgets.get((fila, col))
        if target: target.focus_set()

if __name__ == "__main__":
    app = AplicacionJacobi()
    app.mainloop()