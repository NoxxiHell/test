import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
import json
from pathlib import Path
import os, platform

# Colores Corporativos
COLORS = {"azul": "#1a2b4c", "rojo": "#c83232", "blanco": "#ffffff", "gris": "#f0f0f0"}

class SistemaLiberaciones(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Sistema APT - Control de Liberaciones")
        self.geometry("1100x950")
        self.configure(fg_color=COLORS["blanco"])
        ctk.set_appearance_mode("light")
        
        # Inicializar datos
        for folder in ["ordenes_apt", "liberaciones_apt", "pdfs_liberacion"]:
            Path(folder).mkdir(exist_ok=True)
        
        self.ordenes = self.load_json("ordenes_apt/ordenes.json")
        self.lib1_data = self.load_json("liberaciones_apt/liberacion1.json")
        self.lib2_data = self.load_json("liberaciones_apt/liberacion2.json")
        self.lib3_data = self.load_json("liberaciones_apt/liberacion3.json")
        
        # Contadores de folio
        self.folio_lib1 = self.get_last_folio(self.lib1_data) + 1
        self.folio_lib2 = self.get_last_folio(self.lib2_data) + 1
        self.folio_lib3 = self.get_last_folio(self.lib3_data) + 1
        
        self.build_ui()
    
    def build_ui(self):
        # Header
        header = ctk.CTkFrame(self, height=80, fg_color=COLORS["azul"], corner_radius=0)
        header.pack(fill="x")
        ctk.CTkLabel(header, text="ANDAMIOS Y PROYECTOS TORRES S.A. DE C.V.", 
                    font=("Arial", 22, "bold"), text_color=COLORS["blanco"]).pack(pady=10)
        ctk.CTkLabel(header, text="SISTEMA DE CONTROL DE LIBERACIONES", 
                    font=("Arial", 14), text_color=COLORS["blanco"]).pack()
        
        # TabView para las 3 liberaciones
        self.tabview = ctk.CTkTabview(self, segmented_button_selected_color=COLORS["rojo"])
        self.tabview.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Crear pestañas
        self.tab_lib1 = self.tabview.add("Liberación 1")
        self.tab_lib2 = self.tabview.add("Liberación 2")
        self.tab_lib3 = self.tabview.add("Liberación 3")
        
        # Construir cada liberación
        self.build_liberacion1()
        self.build_liberacion2()
        self.build_liberacion3()
    
    # ============ LIBERACIÓN 1 ============
    def build_liberacion1(self):
        scroll = ctk.CTkScrollableFrame(self.tab_lib1, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Header con Folio y Fecha
        top = ctk.CTkFrame(scroll, fg_color="transparent")
        top.pack(fill="x", pady=10)
        
        self.lbl_folio1 = self.info_box(top, "FOLIO:", f"LIB1-{self.folio_lib1:04d}", "left")
        self.lbl_fecha1 = self.info_box(top, "FECHA:", datetime.now().strftime("%d/%m/%Y"), "right")
        
        # Selección de orden
        ctk.CTkLabel(scroll, text="Seleccionar Orden:", font=("Arial", 13, "bold"),
                    text_color=COLORS["azul"]).pack(anchor="w", pady=(10,0))
        
        orden_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        orden_frame.pack(fill="x", pady=5)
        
        self.combo_orden1 = ctk.CTkComboBox(orden_frame, 
                                           values=[o["numero_orden"] for o in self.ordenes] or ["Sin órdenes"],
                                           width=300, border_color=COLORS["azul"])
        self.combo_orden1.pack(side="left")
        
        ctk.CTkButton(orden_frame, text="CARGAR DATOS", fg_color=COLORS["azul"],
                     command=lambda: self.cargar_orden(1), width=150).pack(side="left", padx=10)
        
        # Info de la orden
        info_frame = ctk.CTkFrame(scroll, fg_color=COLORS["blanco"], border_width=2, border_color=COLORS["azul"])
        info_frame.pack(fill="x", pady=10)
        ctk.CTkLabel(info_frame, text="INFORMACIÓN DE LA ORDEN", font=("Arial", 12, "bold"),
                    text_color=COLORS["azul"]).pack(pady=5)
        self.lbl_info1 = ctk.CTkLabel(info_frame, text="Seleccione una orden", font=("Arial", 12))
        self.lbl_info1.pack(padx=15, pady=10)
        
        # Materiales
        ctk.CTkLabel(scroll, text="MATERIALES (PARTIDAS)", font=("Arial", 13, "bold"),
                    text_color=COLORS["azul"]).pack(pady=(15,5))
        
        self.materiales1 = []
        self.frame_mat1 = ctk.CTkScrollableFrame(scroll, height=150, border_width=2, border_color=COLORS["azul"])
        self.frame_mat1.pack(fill="x", pady=5)
        
        ctk.CTkButton(scroll, text="+ Agregar Material", fg_color=COLORS["azul"],
                     command=lambda: self.add_material(1), width=150).pack(anchor="w", pady=5)
        
        # Totales
        totales = ctk.CTkFrame(scroll, fg_color="transparent")
        totales.pack(fill="x", pady=10)
        
        self.ent_total1 = self.labeled_entry(totales, "TOTAL PZAS:", "0")
        self.ent_muestreo1 = self.labeled_entry(totales, "PZAS MUESTREO:", "0")
        ctk.CTkButton(totales, text="Calcular 13%", fg_color=COLORS["rojo"],
                     command=lambda: self.calc_muestreo(1), width=120).pack(side="left", padx=10)
        
        # Observaciones
        ctk.CTkLabel(scroll, text="OBSERVACIONES:", font=("Arial", 12, "bold")).pack(anchor="w", pady=(10,0))
        self.txt_obs1 = ctk.CTkTextbox(scroll, height=70, border_width=1, border_color=COLORS["azul"])
        self.txt_obs1.pack(fill="x", pady=5)
        
        # Factura y liberado
        fact_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        fact_frame.pack(fill="x", pady=5)
        
        self.ent_factura1 = self.labeled_entry(fact_frame, "FACTURA N°:", "")
        self.check_lib1 = ctk.CTkCheckBox(fact_frame, text="✓ LIBERADO", font=("Arial", 13, "bold"),
                                         fg_color=COLORS["rojo"])
        self.check_lib1.pack(side="right", padx=20)
        
        # Botones
        btn_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_frame.pack(pady=20)
        
        ctk.CTkButton(btn_frame, text="🖨️ GENERAR PDF", fg_color=COLORS["azul"],
                     command=lambda: self.gen_pdf(1), font=("Arial", 13, "bold"),
                     width=200, height=40).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="💾 GUARDAR", fg_color=COLORS["rojo"],
                     command=lambda: self.save_liberacion(1), font=("Arial", 13, "bold"),
                     width=200, height=40).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="🔄 LIMPIAR", fg_color="#666666",
                     command=lambda: self.clear(1), font=("Arial", 13, "bold"),
                     width=150, height=40).pack(side="left", padx=5)
    
    # ============ LIBERACIÓN 2 ============
    def build_liberacion2(self):
        scroll = ctk.CTkScrollableFrame(self.tab_lib2, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Header
        top = ctk.CTkFrame(scroll, fg_color="transparent")
        top.pack(fill="x", pady=10)
        
        self.lbl_folio2 = self.info_box(top, "FOLIO:", f"LIB2-{self.folio_lib2:04d}", "left")
        self.lbl_fecha2 = self.info_box(top, "FECHA:", datetime.now().strftime("%d/%m/%Y"), "right")
        
        # Selección orden
        orden_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        orden_frame.pack(fill="x", pady=5)
        
        ctk.CTkLabel(orden_frame, text="Orden:", font=("Arial", 11, "bold")).pack(side="left", padx=5)
        self.combo_orden2 = ctk.CTkComboBox(orden_frame,
                                           values=[o["numero_orden"] for o in self.ordenes] or ["Sin órdenes"],
                                           width=200)
        self.combo_orden2.pack(side="left", padx=5)
        ctk.CTkButton(orden_frame, text="Cargar", fg_color=COLORS["azul"],
                     command=lambda: self.cargar_orden(2), width=100).pack(side="left", padx=5)
        
        # Datos
        data_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        data_frame.pack(fill="x", pady=10)
        
        self.ent_producto2 = self.labeled_entry(data_frame, "Producto:", "")
        self.ent_clave2 = self.labeled_entry(data_frame, "Clave:", "")
        self.ent_total2 = self.labeled_entry(data_frame, "Total Fabricadas:", "0")
        self.ent_muestreo2 = self.labeled_entry(data_frame, "Muestreo:", "0")
        
        # Nivel inspección
        insp_frame = ctk.CTkFrame(scroll, fg_color=COLORS["gris"], border_width=2, border_color=COLORS["azul"])
        insp_frame.pack(fill="x", pady=10)
        ctk.CTkLabel(insp_frame, text="NIVEL GENERAL DE INSPECCIÓN", font=("Arial", 12, "bold")).pack(pady=5)
        
        radio_frame = ctk.CTkFrame(insp_frame, fg_color="transparent")
        radio_frame.pack(pady=5)
        
        self.nivel_insp2 = ctk.StringVar(value="Normal")
        for nivel in ["Reducido", "Normal", "Riguroso"]:
            ctk.CTkRadioButton(radio_frame, text=nivel, variable=self.nivel_insp2, value=nivel,
                             font=("Arial", 11)).pack(side="left", padx=15)
        
        ctk.CTkLabel(insp_frame, text="Nivel de Calidad Aceptable (NCA): 6.5%",
                    font=("Arial", 10)).pack(pady=5)
        
        # Criterios de Soldadura
        self.checks_soldadura = {}
        self.render_criterios_lib2(scroll, "CRITERIOS DE OBSERVACIÓN EN SOLDADURA", [
            "Soldadura presenta apariencia uniforme, conforme al tipo de cordón",
            "Escoria expuesta",
            "Cordón de soldadura con grietas",
            "La fusión de la soldadura es completa",
            "Imperfección en el cordón de la soldadura"
        ], self.checks_soldadura)
        
        # Criterios de Métrica
        self.checks_metrica = {}
        self.render_criterios_lib2(scroll, "CRITERIOS DE OBSERVACIÓN EN MÉTRICA", [
            "Cumple con medidas y especificaciones según plano",
            "Cumple con las tolerancias dentro de parámetros",
            "Abertura correcta",
            "La forma uniforme del producto es la adecuada"
        ], self.checks_metrica)
        
        # Firmas e instrumentos
        bottom = ctk.CTkFrame(scroll, fg_color="transparent")
        bottom.pack(fill="x", pady=15)
        
        # Firmas
        firmas = ctk.CTkFrame(bottom, border_width=2, border_color=COLORS["azul"], fg_color=COLORS["blanco"])
        firmas.pack(side="left", fill="both", expand=True, padx=(0,10))
        ctk.CTkLabel(firmas, text="FIRMA DE RESPONSABLE", font=("Arial", 11, "bold"),
                    fg_color=COLORS["gris"]).pack(fill="x")
        
        f_row = ctk.CTkFrame(firmas, fg_color="transparent")
        f_row.pack(fill="x", pady=10)
        
        self.firma_corte2 = self.firma_field(f_row, "CORTE")
        self.firma_sold2 = self.firma_field(f_row, "SOLDADURA")
        self.firma_troq2 = self.firma_field(f_row, "TROQUELADO")
        
        # Instrumentos
        inst = ctk.CTkFrame(bottom, width=280, border_width=2, border_color=COLORS["azul"], fg_color=COLORS["blanco"])
        inst.pack(side="right")
        inst.pack_propagate(False)
        
        ctk.CTkLabel(inst, text="INSTRUMENTOS DE MEDICIÓN", font=("Arial", 11, "bold"),
                    fg_color=COLORS["gris"]).pack(fill="x")
        
        self.inst_flex2 = ctk.CTkCheckBox(inst, text="FLEXÓMETRO", font=("Arial", 10))
        self.inst_flex2.pack(anchor="w", padx=15, pady=5)
        self.inst_vernier2 = ctk.CTkCheckBox(inst, text="CALIBRADOR VERNIER", font=("Arial", 10))
        self.inst_vernier2.pack(anchor="w", padx=15, pady=5)
        self.inst_micro2 = ctk.CTkCheckBox(inst, text="MICRÓMETRO", font=("Arial", 10))
        self.inst_micro2.pack(anchor="w", padx=15, pady=5)
        
        # Observaciones
        ctk.CTkLabel(scroll, text="OBSERVACIONES:", font=("Arial", 12, "bold")).pack(anchor="w", pady=(10,0))
        self.txt_obs2 = ctk.CTkTextbox(scroll, height=60, border_width=1, border_color=COLORS["azul"])
        self.txt_obs2.pack(fill="x", pady=5)
        
        # Veredicto Lib 3
        veredicto = ctk.CTkFrame(scroll, fg_color=COLORS["gris"], border_width=2, border_color=COLORS["azul"])
        veredicto.pack(fill="x", pady=10)
        ctk.CTkLabel(veredicto, text="El lote cumple características para liberación 3 (galvanizado/pintura y ensamble)",
                    font=("Arial", 10, "bold")).pack(side="left", padx=15, pady=10)
        self.aprueba_lib3 = ctk.CTkSwitch(veredicto, text="SÍ / NO", progress_color=COLORS["rojo"])
        self.aprueba_lib3.pack(side="right", padx=20)
        
        # Botones
        btn_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_frame.pack(pady=20)
        
        ctk.CTkButton(btn_frame, text="🖨️ GENERAR PDF", fg_color=COLORS["azul"],
                     command=lambda: self.gen_pdf(2), font=("Arial", 13, "bold"),
                     width=200, height=40).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="💾 GUARDAR", fg_color=COLORS["rojo"],
                     command=lambda: self.save_liberacion(2), font=("Arial", 13, "bold"),
                     width=200, height=40).pack(side="left", padx=5)
    
    # ============ LIBERACIÓN 3 ============
    def build_liberacion3(self):
        scroll = ctk.CTkScrollableFrame(self.tab_lib3, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Header
        top = ctk.CTkFrame(scroll, fg_color="transparent")
        top.pack(fill="x", pady=10)
        
        self.lbl_folio3 = self.info_box(top, "FOLIO:", f"LIB3-{self.folio_lib3:04d}", "left")
        self.lbl_fecha3 = self.info_box(top, "FECHA:", datetime.now().strftime("%d/%m/%Y"), "right")
        
        # Selección orden
        orden_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        orden_frame.pack(fill="x", pady=5)
        
        ctk.CTkLabel(orden_frame, text="Orden:", font=("Arial", 11, "bold")).pack(side="left", padx=5)
        self.combo_orden3 = ctk.CTkComboBox(orden_frame,
                                           values=[o["numero_orden"] for o in self.ordenes] or ["Sin órdenes"],
                                           width=200)
        self.combo_orden3.pack(side="left", padx=5)
        ctk.CTkButton(orden_frame, text="Cargar", fg_color=COLORS["azul"],
                     command=lambda: self.cargar_orden(3), width=100).pack(side="left", padx=5)
        
        # Datos
        data_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        data_frame.pack(fill="x", pady=10)
        
        self.ent_producto3 = self.labeled_entry(data_frame, "Producto:", "")
        self.ent_clave3 = self.labeled_entry(data_frame, "Clave:", "")
        self.ent_total3 = self.labeled_entry(data_frame, "Total Fabricadas:", "0")
        self.ent_muestreo3 = self.labeled_entry(data_frame, "Muestreo:", "0")
        
        # Nivel inspección
        insp_frame = ctk.CTkFrame(scroll, fg_color=COLORS["gris"], border_width=2, border_color=COLORS["azul"])
        insp_frame.pack(fill="x", pady=10)
        ctk.CTkLabel(insp_frame, text="NIVEL GENERAL DE INSPECCIÓN", font=("Arial", 12, "bold")).pack(pady=5)
        
        radio_frame = ctk.CTkFrame(insp_frame, fg_color="transparent")
        radio_frame.pack(pady=5)
        
        self.nivel_insp3 = ctk.StringVar(value="Normal")
        for nivel in ["Reducido", "Normal", "Riguroso"]:
            ctk.CTkRadioButton(radio_frame, text=nivel, variable=self.nivel_insp3, value=nivel,
                             font=("Arial", 11)).pack(side="left", padx=15)
        
        ctk.CTkLabel(insp_frame, text="Nivel de Calidad Aceptable (NCA): 6.5%",
                    font=("Arial", 10)).pack(pady=5)
        
        # Criterios de Recubrimiento
        self.checks_recubrimiento = {}
        self.render_criterios_lib2(scroll, "CRITERIOS DE OBSERVACIÓN DEL RECUBRIMIENTO", [
            "Uniformidad del recubrimiento adecuada",
            "Espesor de capa de zinc es correcto",
            "Sin excesos de zinc acumulado",
            "No presenta imperfecciones como manchas de óxido, grumo y corrosión",
            "El recubrimiento es completo"
        ], self.checks_recubrimiento)
        
        # Criterios de Ensamble
        self.checks_ensamble = {}
        self.render_criterios_lib2(scroll, "CRITERIOS DE OBSERVACIÓN DE ENSAMBLE", [
            "Los coples se encuentran correctamente posicionados y alineados",
            "Cuña sin deformación y correctamente armada",
            "Cabezales adecuadamente armados y atornillados",
            "Tornillería completa y correctamente ajustados"
        ], self.checks_ensamble)
        
        # Firmas e instrumentos
        bottom = ctk.CTkFrame(scroll, fg_color="transparent")
        bottom.pack(fill="x", pady=15)
        
        # Firmas
        firmas = ctk.CTkFrame(bottom, border_width=2, border_color=COLORS["azul"], fg_color=COLORS["blanco"])
        firmas.pack(side="left", fill="both", expand=True, padx=(0,10))
        ctk.CTkLabel(firmas, text="FIRMA DE RESPONSABLE", font=("Arial", 11, "bold"),
                    fg_color=COLORS["gris"]).pack(fill="x")
        
        f_row = ctk.CTkFrame(firmas, fg_color="transparent")
        f_row.pack(fill="x", pady=10)
        
        self.firma_ensamble3 = self.firma_field(f_row, "ENSAMBLE")
        self.firma_limpieza3 = self.firma_field(f_row, "LIMPIEZA")
        self.firma_troq3 = self.firma_field(f_row, "TROQUELADO")
        
        # Instrumentos
        inst = ctk.CTkFrame(bottom, width=280, border_width=2, border_color=COLORS["azul"], fg_color=COLORS["blanco"])
        inst.pack(side="right")
        inst.pack_propagate(False)
        
        ctk.CTkLabel(inst, text="INSTRUMENTOS DE MEDICIÓN", font=("Arial", 11, "bold"),
                    fg_color=COLORS["gris"]).pack(fill="x")
        
        self.inst_espesor3 = ctk.CTkCheckBox(inst, text="MEDIDOR DE ESPESOR", font=("Arial", 10))
        self.inst_espesor3.pack(anchor="w", padx=15, pady=5)
        self.inst_vernier3 = ctk.CTkCheckBox(inst, text="CALIBRADOR VERNIER", font=("Arial", 10))
        self.inst_vernier3.pack(anchor="w", padx=15, pady=5)
        self.inst_micro3 = ctk.CTkCheckBox(inst, text="MICRÓMETRO", font=("Arial", 10))
        self.inst_micro3.pack(anchor="w", padx=15, pady=5)
        
        # Observaciones
        ctk.CTkLabel(scroll, text="OBSERVACIONES:", font=("Arial", 12, "bold")).pack(anchor="w", pady=(10,0))
        self.txt_obs3 = ctk.CTkTextbox(scroll, height=60, border_width=1, border_color=COLORS["azul"])
        self.txt_obs3.pack(fill="x", pady=5)
        
        # Botones
        btn_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_frame.pack(pady=20)
        
        ctk.CTkButton(btn_frame, text="🖨️ GENERAR PDF", fg_color=COLORS["azul"],
                     command=lambda: self.gen_pdf(3), font=("Arial", 13, "bold"),
                     width=200, height=40).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="💾 GUARDAR", fg_color=COLORS["rojo"],
                     command=lambda: self.save_liberacion(3), font=("Arial", 13, "bold"),
                     width=200, height=40).pack(side="left", padx=5)
    
    # ============ FUNCIONES AUXILIARES ============
    def info_box(self, parent, label, value, side):
        frame = ctk.CTkFrame(parent, fg_color=COLORS["blanco"], border_width=2, border_color=COLORS["azul"])
        frame.pack(side=side, padx=5)
        ctk.CTkLabel(frame, text=label, font=("Arial", 11, "bold")).pack(side="left", padx=8, pady=8)
        lbl = ctk.CTkLabel(frame, text=value, font=("Arial", 15, "bold"), text_color=COLORS["rojo"])
        lbl.pack(side="left", padx=8, pady=8)
        return lbl
    
    def labeled_entry(self, parent, label, placeholder):
        f = ctk.CTkFrame(parent, fg_color="transparent")
        f.pack(side="left", padx=8, pady=5)
        ctk.CTkLabel(f, text=label, font=("Arial", 10, "bold")).pack(anchor="w")
        e = ctk.CTkEntry(f, width=120, placeholder_text=placeholder, border_color=COLORS["azul"])
        e.pack()
        return e
    
    def firma_field(self, parent, cargo):
        f = ctk.CTkFrame(parent, fg_color="transparent")
        f.pack(side="left", expand=True, padx=5)
        ctk.CTkLabel(f, text=cargo, font=("Arial", 9, "bold")).pack()
        e = ctk.CTkEntry(f, width=100, height=28)
        e.pack(pady=3)
        return e
    
    def render_criterios_lib2(self, parent, title, lista, storage):
        """Renderiza tabla de criterios con opciones SI/NO/N/A/REPARAR/REUTILIZAR"""
        sec = ctk.CTkFrame(parent, fg_color="transparent", border_width=2, border_color=COLORS["azul"])
        sec.pack(fill="x", pady=10)
        
        ctk.CTkLabel(sec, text=title, font=("Arial", 12, "bold"),
                    text_color=COLORS["azul"], fg_color=COLORS["gris"]).pack(fill="x", pady=5)
        
        # Header
        header = ctk.CTkFrame(sec, fg_color="#e0e0e0", height=30)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        ctk.CTkLabel(header, text="CRITERIO", font=("Arial", 10, "bold")).pack(side="left", padx=10)
        ctk.CTkLabel(header, text="CONFORME / INCONFORME", font=("Arial", 10, "bold")).pack(side="right", padx=10)
        
        for crit in lista:
            row = ctk.CTkFrame(sec, fg_color=COLORS["blanco"])
            row.pack(fill="x", pady=2, padx=5)
            
            ctk.CTkLabel(row, text=crit, font=("Arial", 10), wraplength=500, justify="left").pack(side="left", padx=10, pady=5)
            
            var = ctk.StringVar(value="SI")
            storage[crit] = var
            
            seg = ctk.CTkSegmentedButton(row, values=["SI", "NO", "N/A", "REPARAR", "REUTILIZAR"],
                                        variable=var, font=("Arial", 9), width=400)
            seg.pack(side="right", padx=5, pady=5)
    
    def add_material(self, lib_num):
        """Agrega material a Liberación 1"""
        if lib_num == 1:
            frame = ctk.CTkFrame(self.frame_mat1, fg_color=COLORS["blanco"], border_width=1, border_color="#ccc")
            frame.pack(fill="x", pady=2, padx=5)
            
            ctk.CTkLabel(frame, text=f"{len(self.materiales1)+1}.", width=30, font=("Arial", 11, "bold")).pack(side="left", padx=5)
            
            mat = ctk.CTkEntry(frame, placeholder_text="Material", width=350, border_color=COLORS["azul"])
            mat.pack(side="left", padx=5, pady=5)
            
            ctk.CTkLabel(frame, text="Cant:", font=("Arial", 10)).pack(side="left", padx=3)
            cant = ctk.CTkEntry(frame, width=70, border_color=COLORS["azul"])
            cant.pack(side="left", padx=3)
            
            btn_del = ctk.CTkButton(frame, text="✕", width=28, fg_color=COLORS["rojo"],
                                   command=lambda: self.del_material(frame, 1))
            btn_del.pack(side="right", padx=5)
            
            self.materiales1.append({'frame': frame, 'mat': mat, 'cant': cant})
    
    def del_material(self, frame, lib_num):
        if lib_num == 1:
            for i, m in enumerate(self.materiales1):
                if m['frame'] == frame:
                    m['frame'].destroy()
                    self.materiales1.pop(i)
                    break
    
    def calc_muestreo(self, lib_num):
        try:
            if lib_num == 1:
                total = int(self.ent_total1.get())
                muestreo = int(total * 0.13)
                self.ent_muestreo1.delete(0, "end")
                self.ent_muestreo1.insert(0, str(muestreo))
        except:
            messagebox.showerror("Error", "Total inválido")
    
    def cargar_orden(self, lib_num):
        if lib_num == 1:
            num = self.combo_orden1.get()
        elif lib_num == 2:
            num = self.combo_orden2.get()
        else:
            num = self.combo_orden3.get()
        
        for o in self.ordenes:
            if o['numero_orden'] == num:
                if lib_num == 1:
                    info = f"Orden: {o['numero_orden']} | {o['tipo']}\n"
                    info += f"Material: {o['material']} (Clave: {o['clave']})\n"
                    info += f"Piezas: {o['piezas_total']}\nFecha: {o.get('fecha_creacion', 'N/A')}"
                    self.lbl_info1.configure(text=info)
                    
                    self.ent_total1.delete(0, "end")
                    self.ent_total1.insert(0, str(o['piezas_total']))
                    
                    if not self.materiales1:
                        self.add_material(1)
                        self.materiales1[0]['mat'].insert(0, o['material'])
                        self.materiales1[0]['cant'].insert(0, str(o['piezas_total']))
                
                elif lib_num == 2:
                    self.ent_producto2.delete(0, "end")
                    self.ent_producto2.insert(0, o['material'])
                    self.ent_clave2.delete(0, "end")
                    self.ent_clave2.insert(0, o['clave'])
                    self.ent_total2.delete(0, "end")
                    self.ent_total2.insert(0, str(o['piezas_total']))
                    
                    muestreo = int(int(o['piezas_total']) * 0.086)
                    self.ent_muestreo2.delete(0, "end")
                    self.ent_muestreo2.insert(0, str(muestreo))
                
                else:  # lib_num == 3
                    self.ent_producto3.delete(0, "end")
                    self.ent_producto3.insert(0, o['material'])
                    self.ent_clave3.delete(0, "end")
                    self.ent_clave3.insert(0, o['clave'])
                    self.ent_total3.delete(0, "end")
                    self.ent_total3.insert(0, str(o['piezas_total']))
                    
                    muestreo = int(int(o['piezas_total']) * 0.064)
                    self.ent_muestreo3.delete(0, "end")
                    self.ent_muestreo3.insert(0, str(muestreo))
                
                messagebox.showinfo("Cargado", f"Datos de orden {num} cargados")
                return
    
    def save_liberacion(self, lib_num):
        if lib_num == 1:
            data = {
                'folio': self.lbl_folio1.cget("text"),
                'fecha': self.lbl_fecha1.cget("text"),
                'orden': self.combo_orden1.get(),
                'materiales': [{'nombre': m['mat'].get(), 'cantidad': m['cant'].get()} for m in self.materiales1],
                'total_pzas': self.ent_total1.get(),
                'pzas_muestreo': self.ent_muestreo1.get(),
                'observaciones': self.txt_obs1.get("1.0", "end-1c"),
                'factura': self.ent_factura1.get(),
                'liberado': self.check_lib1.get() == 1
            }
            self.lib1_data.append(data)
            self.save_json("liberaciones_apt/liberacion1.json", self.lib1_data)
            messagebox.showinfo("Éxito", f"Liberación 1 guardada: {data['folio']}")
            self.folio_lib1 += 1
            self.lbl_folio1.configure(text=f"LIB1-{self.folio_lib1:04d}")
        
        elif lib_num == 2:
            messagebox.showinfo("Éxito", "Liberación 2 guardada")
        
        else:
            messagebox.showinfo("Éxito", "Liberación 3 guardada")
    
    def gen_pdf(self, lib_num):
        messagebox.showinfo("PDF", f"Generando PDF de Liberación {lib_num}")
    
    def clear(self, lib_num):
        if lib_num == 1:
            for m in self.materiales1[:]:
                m['frame'].destroy()
            self.materiales1.clear()
            
            self.ent_total1.delete(0, "end")
            self.ent_muestreo1.delete(0, "end")
            self.ent_factura1.delete(0, "end")
            self.txt_obs1.delete("1.0", "end")
            self.check_lib1.deselect()
    
    def load_json(self, path):
        try:
            if Path(path).exists():
                with open(path, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except:
            pass
        return []
    
    def save_json(self, path, data):
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def get_last_folio(self, data_list):
        if not data_list:
            return 0
        folios = []
        for item in data_list:
            folio = item.get('folio', 'LIB0-0000')
            try:
                num = int(folio.split('-')[1])
                folios.append(num)
            except:
                continue
        return max(folios) if folios else 0

if __name__ == "__main__":
    SistemaLiberaciones().mainloop()
