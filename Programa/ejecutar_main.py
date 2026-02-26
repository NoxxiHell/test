# main.py
import customtkinter as ctk
from pathlib import Path

# Importamos las configuraciones y funciones base
from config import AZUL_MARINO, BLANCO, cargar_json, cargar_base_datos

# Importamos las vistas (Pestañas)
from tab_liberacion1 import TabLiberacion
from orden_fabricacion import TabOrden

class AppAndamios(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Sistema APT - Control de Producción")
        self.geometry("1000x900")
        self.configure(fg_color=BLANCO)
        ctk.set_appearance_mode("light")

        # Crear carpetas si no existen
        for folder in ["ordenes_apt", "pdfs_ordenes", "liberaciones_apt"]:
            Path(folder).mkdir(exist_ok=True)

        # Cargar base de datos y JSONs
        self.ordenes         = cargar_json("ordenes_apt/ordenes.json")
        self.lib1_data       = cargar_json("liberaciones_apt/liberaciones1.json")
        self.base_datos      = cargar_base_datos()
        self.lista_productos = sorted(self.base_datos.keys())

        # ── Header ────────────────────────────────────────────
        header = ctk.CTkFrame(self, height=80, fg_color=AZUL_MARINO, corner_radius=0)
        header.pack(fill="x", side="top")
        ctk.CTkLabel(header, text="ANDAMIOS Y PROYECTOS TORRES S.A. DE C.V.",
                     font=("Arial", 22, "bold"), text_color=BLANCO).pack(pady=20)

        # ── Contenedor Principal (Reemplaza a las pestañas) ───
        self.content_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.content_frame.pack(padx=20, pady=10, fill="both", expand=True)

        # ── Inyectar las Vistas ───────────────────────────────
        self.vista_liberacion = TabLiberacion(self.content_frame, app_principal=self, lib1_data=self.lib1_data)
        self.vista_orden = TabOrden(self.content_frame, app_principal=self, ordenes=self.ordenes, 
                                    base_datos=self.base_datos, lista_productos=self.lista_productos)

        # Mostrar Liberación 1 por defecto al abrir el programa
        self.cambiar_vista("liberacion")

    def cambiar_vista(self, nombre_vista):
        """Oculta todas las vistas y muestra solo la solicitada"""
        self.vista_liberacion.pack_forget()
        self.vista_orden.pack_forget()

        if nombre_vista == "liberacion":
            self.vista_liberacion.pack(fill="both", expand=True)
        elif nombre_vista == "orden":
            self.vista_orden.pack(fill="both", expand=True)


if __name__ == "__main__":
    app = AppAndamios()
    app.mainloop()