# main.py
import customtkinter as ctk
from pathlib import Path

# Importamos las configuraciones y funciones base
from config import AZUL_MARINO, BLANCO, cargar_json, cargar_base_datos

# Importamos las vistas (Pestañas) que acabamos de crear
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

        # ── Tabs ──────────────────────────────────────────────
        self.tabview = ctk.CTkTabview(self, segmented_button_selected_color="#c83232")
        self.tabview.pack(padx=20, pady=10, fill="both", expand=True)

        # Agregar las pestañas al visor
        self.tab_lib1  = self.tabview.add("📦 Liberación 1")
        self.tab_orden = self.tabview.add("Orden de Fabricación")

        # ── Inyectar las Vistas ───────────────────────────────
        # Le pasamos `app_principal=self` para que las pestañas puedan hablarse entre ellas (ej. cambiar de tab)
        
        self.vista_liberacion = TabLiberacion(self.tab_lib1, app_principal=self, lib1_data=self.lib1_data)
        self.vista_liberacion.pack(fill="both", expand=True)

        self.vista_orden = TabOrden(self.tab_orden, app_principal=self, ordenes=self.ordenes, 
                                    base_datos=self.base_datos, lista_productos=self.lista_productos)
        self.vista_orden.pack(fill="both", expand=True)


if __name__ == "__main__":
    app = AppAndamios()
    app.mainloop()