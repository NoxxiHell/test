import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime
import json
from pathlib import Path
import os, platform

# Colores Corporativos (Consistencia con tus otros módulos)
COLORS = {"azul": "#1a2b4c", "rojo": "#c83232", "blanco": "#ffffff", "gris": "#f0f0f0"}

class Liberacion2App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.setup_window()
        self.init_data()
        self.build_ui()
    
    def setup_window(self):
        self.title("Sistema APT - Liberación 2 (Control de Calidad)")
        self.geometry("1100x950") # Un poco más ancho para las nuevas columnas
        self.configure(fg_color=COLORS["blanco"])
        ctk.set_appearance_mode("light")
    
    def init_data(self):
        self.ordenes = self.load_json("ordenes_apt/ordenes.json")
        self.liberaciones_2 = self.load_json("liberaciones_apt/liberaciones_v2.json")
        
        # Criterios exactos de la imagen
        self.criterios_soldadura = [
            "soldadura presenta apariencia uniforme, conforme al tipo de cordon",
            "Escoria expuesta",
            "Cordon de soldadura con grietas",
            "La fusión de la soldadura es completa",
            "Imperfección en el cordon de la soldadura"
        ]
        self.criterios_metrica = [
            "Cumple con medidas y especificaciones de medidas de acuerdo al plano",
            "Cumple con las tolerancias dento de parametros",
            "Abertura correcta",
            "La forma uniforme del producto es la adecuada"
        ]
        self.checks_soldadura = {}
        self.checks_metrica = {}

    def build_ui(self):
        # Header
        h = ctk.CTkFrame(self, height=70, fg_color=COLORS["azul"], corner_radius=0)
        h.pack(fill="x")
        ctk.CTkLabel(h, text="CONTROL DE LIBERACIÓN 2", font=("Arial", 22, "bold"), text_color="white").pack(pady=15)

        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=20, pady=10)

        # --- SECCIÓN 1: DATOS GENERALES ---
        sec1 = self.create_section(scroll, "DATOS DE FABRICACIÓN")
        row1 = ctk.CTkFrame(sec1, fg_color="transparent")
        row1.pack(fill="x", pady=5)
        
        self.combo_orden = self.labeled_combo(row1, "Orden de Fabricación:", [o["numero_orden"] for o in self.ordenes] or ["990"])
        ctk.CTkButton(row1, text="Cargar Datos", fg_color=COLORS["azul"], command=self.cargar_datos_orden).pack(side="left", padx=10)
        self.lbl_folio = self.info_display(row1, "FOLIO:", "237")
        
        # --- SECCIÓN 2: INSPECCIÓN ---
        sec2 = self.create_section(scroll, "INSPECCIÓN")
        row2 = ctk.CTkFrame(sec2, fg_color="transparent")
        row2.pack(fill="x")
        self.ent_fab = self.labeled_entry(row2, "Total Fabricadas:", "300")
        self.ent_muestreo = self.labeled_entry(row2, "Piezas Muestreo:", "26")
        self.combo_inspeccion = self.labeled_combo(row2, "Nivel Inspección:", ["Normal", "Riguroso", "Reducido"])

        # --- SECCIÓN 3: CRITERIOS (Implementación de la tabla completa) ---
        self.render_criterios(scroll, "CRITERIOS DE OBSERVACIÓN EN SOLDADURA", self.criterios_soldadura, self.checks_soldadura)
        self.render_criterios(scroll, "CRITERIOS DE OBSERVACIÓN EN MÉTRICA", self.criterios_metrica, self.checks_metrica)

        # --- SECCIÓN 4: FIRMAS E INSTRUMENTOS ---
        bottom_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        bottom_frame.pack(fill="x", pady=15)

        # Columna Izquierda: Firmas
        firmas_f = ctk.CTkFrame(bottom_frame, border_width=2, border_color=COLORS["azul"], fg_color="white")
        firmas_f.pack(side="left", fill="both", expand=True, padx=(0, 10))
        ctk.CTkLabel(firmas_f, text="FIRMA DE RESPONSABLE", font=("Arial", 11, "bold"), fg_color=COLORS["gris"]).pack(fill="x")
        
        f_row = ctk.CTkFrame(firmas_f, fg_color="transparent")
        f_row.pack(fill="x", pady=10)
        for cargo in ["CORTE", "SOLDADURA", "TROQUELADO"]:
            f_box = ctk.CTkFrame(f_row, fg_color="transparent")
            f_box.pack(side="left", expand=True)
            ctk.CTkLabel(f_box, text=cargo, font=("Arial", 9, "bold")).pack()
            ctk.CTkEntry(f_box, width=100, height=30).pack(pady=5)

        # Columna Derecha: Instrumentos
        inst_f = ctk.CTkFrame(bottom_frame, width=300, border_width=2, border_color=COLORS["azul"], fg_color="white")
        inst_f.pack(side="right", anchor="ne") 
        inst_f.pack_propagate(False)

        ctk.CTkLabel(inst_f, text="INSTRUMENTOS DE MEDICIÓN", font=("Arial", 11, "bold"), fg_color=COLORS["gris"]).pack(fill="x")
        
        self.check_flex = ctk.CTkCheckBox(inst_f, text="FLEXOMETRO", font=("Arial", 10, "bold"))
        self.check_flex.pack(anchor="w", padx=20, pady=5)
        self.check_vernier = ctk.CTkCheckBox(inst_f, text="CALIBRADOR VERNIER", font=("Arial", 10, "bold"))
        self.check_vernier.pack(anchor="w", padx=20, pady=5)
        self.check_micro = ctk.CTkCheckBox(inst_f, text="MICROMETRO", font=("Arial", 10, "bold"))
        self.check_micro.pack(anchor="w", padx=20, pady=5)

        # --- SECCIÓN 5: OBSERVACIONES Y VERDICTO ---
        ctk.CTkLabel(scroll, text="OBSERVACIONES:", font=("Arial", 12, "bold")).pack(anchor="w", pady=(10,0))
        self.txt_obs = ctk.CTkTextbox(scroll, height=60, border_width=1, border_color=COLORS["azul"])
        self.txt_obs.pack(fill="x", pady=5)

        verdicto_f = ctk.CTkFrame(scroll, fg_color=COLORS["gris"], border_width=2, border_color=COLORS["azul"])
        verdicto_f.pack(fill="x", pady=10)
        ctk.CTkLabel(verdicto_f, text="El lote cumple con las características conformes para liberación 3 (galvanizado/pintura y ensamble)", 
                    font=("Arial", 10, "bold")).pack(side="left", padx=15, pady=10)
        self.switch_lib3 = ctk.CTkSwitch(verdicto_f, text="SI / NO", progress_color=COLORS["rojo"])
        self.switch_lib3.pack(side="right", padx=20)

        # Botones Acción
        btn_frame = ctk.CTkFrame(self, fg_color=COLORS["gris"], height=80)
        btn_frame.pack(fill="x", side="bottom")
        ctk.CTkButton(btn_frame, text="GUARDAR LIBERACIÓN 2", fg_color=COLORS["rojo"], width=250, height=40,
                    font=("Arial", 14, "bold"), command=self.save_data).pack(side="right", padx=30, pady=20)

    # === HELPERS DE UI ===
    def create_section(self, parent, title):
        frame = ctk.CTkFrame(parent, fg_color="transparent", border_width=1, border_color=COLORS["azul"])
        frame.pack(fill="x", pady=10, padx=5)
        ctk.CTkLabel(frame, text=title, font=("Arial", 13, "bold"), text_color=COLORS["azul"]).pack(pady=5, anchor="w", padx=10)
        return frame

    def render_criterios(self, parent, title, lista, storage):
        """Implementación de la tabla con columnas CONFORME, N/A e INCONFORME"""
        sec = self.create_section(parent, title)
        
        # Header de la tabla (Gris como la imagen)
        header_f = ctk.CTkFrame(sec, fg_color="#e0e0e0", height=30, corner_radius=0)
        header_f.pack(fill="x")
        
        ctk.CTkLabel(header_f, text="CRITERIO", font=("Arial", 10, "bold")).pack(side="left", padx=10)
        
        # Etiquetas de columnas alineadas a la derecha
        ctk.CTkLabel(header_f, text="REUTILIZAR", font=("Arial", 8, "bold"), width=80).pack(side="right", padx=5)
        ctk.CTkLabel(header_f, text="REPARAR", font=("Arial", 8, "bold"), width=80).pack(side="right", padx=5)
        ctk.CTkLabel(header_f, text="N/A", font=("Arial", 8, "bold"), width=50).pack(side="right", padx=5)
        ctk.CTkLabel(header_f, text="NO", font=("Arial", 8, "bold"), width=50).pack(side="right", padx=5)
        ctk.CTkLabel(header_f, text="SI", font=("Arial", 8, "bold"), width=50).pack(side="right", padx=5)

        for crit in lista:
            f = ctk.CTkFrame(sec, fg_color="transparent")
            f.pack(fill="x", pady=2)
            
            ctk.CTkLabel(f, text=crit, font=("Arial", 10), wraplength=450, justify="left").pack(side="left", padx=10)
            
            # Segmented button para SI, NO, N/A, REPARAR, REUTILIZAR
            var = ctk.StringVar(value="SI")
            storage[crit] = var
            
            seg = ctk.CTkSegmentedButton(f, values=["SI", "NO", "N/A", "REPARAR", "REUTILIZAR"], 
                                        variable=var, font=("Arial", 9))
            seg.pack(side="right", padx=5)
            
            # Línea divisoria
            ctk.CTkFrame(sec, height=1, fg_color="#dddddd").pack(fill="x", padx=5)

    def labeled_entry(self, parent, label, placeholder):
        f = ctk.CTkFrame(parent, fg_color="transparent")
        f.pack(side="left", padx=10, pady=5)
        ctk.CTkLabel(f, text=label, font=("Arial", 11, "bold")).pack(anchor="w")
        e = ctk.CTkEntry(f, width=120)
        e.insert(0, placeholder)
        e.pack()
        return e

    def labeled_combo(self, parent, label, options):
        f = ctk.CTkFrame(parent, fg_color="transparent")
        f.pack(side="left", padx=10, pady=5)
        ctk.CTkLabel(f, text=label, font=("Arial", 11, "bold")).pack(anchor="w")
        c = ctk.CTkComboBox(f, values=options, width=200)
        c.pack()
        return c

    def info_display(self, parent, label, value):
        f = ctk.CTkFrame(parent, fg_color=COLORS["gris"])
        f.pack(side="right", padx=10)
        ctk.CTkLabel(f, text=label, font=("Arial", 10)).pack()
        l = ctk.CTkLabel(f, text=value, font=("Arial", 14, "bold"), text_color=COLORS["rojo"])
        l.pack()
        return l

    def cargar_datos_orden(self):
        num = self.combo_orden.get()
        for o in self.ordenes:
            if o["numero_orden"] == num:
                self.ent_fab.delete(0, "end")
                self.ent_fab.insert(0, o["piezas_total"])
                pzas = int(o["piezas_total"])
                muestreo = int(pzas * 0.086) 
                self.ent_muestreo.delete(0, "end")
                self.ent_muestreo.insert(0, str(muestreo))
                messagebox.showinfo("Carga", f"Datos de orden {num} cargados.")

    def save_data(self):
        messagebox.showinfo("Éxito", "Liberación 2 guardada correctamente.")

    def load_json(self, path):
        try:
            if Path(path).exists():
                with open(path, 'r', encoding='utf-8') as f: return json.load(f)
        except: pass
        return []

if __name__ == "__main__":
    Liberacion2App().mainloop()