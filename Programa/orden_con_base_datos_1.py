import customtkinter as ctk
from tkinter import messagebox
import subprocess, sys, json, os, platform
from pathlib import Path
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER
import openpyxl

# Colores Corporativos
AZUL_MARINO = "#1a2b4c"
ROJO_APT = "#c83232"
BLANCO = "#ffffff"

# ============================================================
# CARGAR BASE DE DATOS DESDE EL EXCEL
# ============================================================
def cargar_base_datos():
    """Lee la hoja 'basededatos' del Excel y devuelve un dict indexado por descripción"""
    rutas_excel = [
        "anteproyecto\FIG03-05 Orden de Fabricación.xlsx",
        "base_datos_apt.xlsx",
        
    ]
    
    for ruta in rutas_excel:
        if Path(ruta).exists():
            try:
                wb = openpyxl.load_workbook(ruta, data_only=True)
                ws = wb['basededatos']
                
                productos = {}
                for row in ws.iter_rows(min_row=2, values_only=True):
                    if not row[2]:  # Si no hay descripción, saltar
                        continue
                    
                    descripcion = str(row[2]).strip()
                    productos[descripcion] = {
                        'clave': row[1] if row[1] else '',
                        'componentes': [],
                        'observaciones': str(row[25]).strip() if row[25] and str(row[25]) != '#VALUE!' else ''
                    }
                    
                    # Cargar hasta 7 componentes (columnas 3-24, grupos de 3)
                    for i in range(7):
                        base = 3 + (i * 3)  # Material, Dimensión, Piezas
                        if base + 2 < len(row):
                            mat = row[base]
                            dim = row[base + 1]
                            pzas = row[base + 2]
                            
                            if mat and str(mat).strip() not in ('-', '', 'None'):
                                productos[descripcion]['componentes'].append({
                                    'material': str(mat).strip(),
                                    'dimensiones': str(dim).strip() if dim and str(dim) != '-' else '',
                                    'piezas_tira': str(pzas).strip() if pzas and str(pzas) not in ('-', 'None') else ''
                                })
                
                print(f"✓ Base de datos cargada: {len(productos)} productos desde '{ruta}'")
                return productos
            except Exception as e:
                print(f"Error leyendo {ruta}: {e}")
    
    print("⚠ No se encontró el Excel. Iniciando sin base de datos.")
    return {}


class AppAndamios(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Sistema APT - Control de Producción")
        self.geometry("1000x900")
        self.configure(fg_color=BLANCO)
        ctk.set_appearance_mode("light")
        
        for folder in ["ordenes_apt", "pdfs_ordenes"]:
            Path(folder).mkdir(exist_ok=True)
        
        self.ordenes = self.cargar_ordenes()
        self.componentes = []
        
        # Cargar base de datos del Excel
        self.base_datos = cargar_base_datos()
        self.lista_productos = sorted(self.base_datos.keys())

        # Header
        header = ctk.CTkFrame(self, height=80, fg_color=AZUL_MARINO, corner_radius=0)
        header.pack(fill="x", side="top")
        ctk.CTkLabel(header, text="ANDAMIOS Y PROYECTOS TORRES S.A. DE C.V.", 
                    font=("Arial", 22, "bold"), text_color=BLANCO).pack(pady=20)

        self.tabview = ctk.CTkTabview(self, segmented_button_selected_color=ROJO_APT)
        self.tabview.pack(padx=20, pady=10, fill="both", expand=True)
        
        self.tab_orden = self.tabview.add("Orden de Fabricación")
        self.setup_orden_tab()

    def setup_orden_tab(self):
        ctk.CTkLabel(self.tab_orden, text="ORDEN DE FABRICACIÓN (FIG03-05)", 
                    font=("Arial", 18, "bold"), text_color=AZUL_MARINO).pack(pady=15)

        scroll = ctk.CTkScrollableFrame(self.tab_orden, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=40, pady=10)

        # --- TIPO DE ORDEN Y N° ORDEN ---
        top = ctk.CTkFrame(scroll, fg_color="transparent")
        top.pack(fill="x", pady=10)
        
        left = ctk.CTkFrame(top, fg_color="transparent")
        left.pack(side="left", fill="x", expand=True)
        self.combo_tipo = self.crear_combo(left, "Tipo de Orden:", ["ESTANDAR", "PRIORITARIO"])
        
        right = ctk.CTkFrame(top, fg_color="transparent")
        right.pack(side="right")
        self.ent_orden = self.crear_campo(right, "Orden N°:", "510", 150)
        
        # Fecha automática
        f_frame = ctk.CTkFrame(right, fg_color="transparent")
        f_frame.pack(pady=4, side="left", padx=5)
        ctk.CTkLabel(f_frame, text="Fecha:", font=("Arial", 11, "bold")).pack(anchor="w")
        self.lbl_fecha = ctk.CTkLabel(f_frame, text=datetime.now().strftime("%d/%m/%Y"),
                                     font=("Arial", 11), fg_color="#f0f0f0", corner_radius=5,
                                     width=150, height=28)
        self.lbl_fecha.pack()

        # --- BUSCADOR DE PRODUCTO (CLAVE + DESCRIPCIÓN) ---
        ctk.CTkLabel(scroll, text="BUSCAR PRODUCTO", 
                    font=("Arial", 14, "bold"), text_color=AZUL_MARINO).pack(pady=(15,5), anchor="w")
        
        buscar_frame = ctk.CTkFrame(scroll, fg_color="#f8f8f8", border_width=2, border_color=AZUL_MARINO)
        buscar_frame.pack(fill="x", pady=5)
        
        ctk.CTkLabel(buscar_frame, text="Seleccionar Producto:", 
                    font=("Arial", 11, "bold")).pack(anchor="w", padx=10, pady=(8,0))
        
        self.combo_producto = ctk.CTkComboBox(
            buscar_frame,
            values=self.lista_productos if self.lista_productos else ["Sin base de datos"],
            width=700, height=32,
            border_color=AZUL_MARINO,
            button_color=AZUL_MARINO,
            font=("Arial", 11),
            command=self.on_producto_seleccionado
        )
        self.combo_producto.pack(padx=10, pady=8, fill="x")
        
        ctk.CTkButton(buscar_frame, text="⚡ CARGAR DATOS DEL PRODUCTO", 
                     fg_color=ROJO_APT, hover_color=AZUL_MARINO,
                     font=("Arial", 12, "bold"),
                     command=self.cargar_producto, width=280, height=32).pack(padx=10, pady=(0,10))

        # --- MATERIAL A FABRICAR ---
        ctk.CTkLabel(scroll, text="MATERIAL A FABRICAR", 
                    font=("Arial", 14, "bold"), text_color=AZUL_MARINO).pack(pady=(15,5), anchor="w")
        
        self.ent_material = ctk.CTkEntry(scroll, placeholder_text="Nombre del producto",
                                        border_color=AZUL_MARINO, height=35, font=("Arial", 12))
        self.ent_material.pack(fill="x", pady=5)
        
        mat_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        mat_frame.pack(fill="x", pady=5)
        self.ent_clave = self.crear_campo(mat_frame, "Clave:", "179", 150)
        self.ent_piezas_total = self.crear_campo(mat_frame, "Piezas a Fabricar:", "300", 150)

        # --- TABLA DE COMPONENTES ---
        ctk.CTkLabel(scroll, text="COMPONENTES", 
                    font=("Arial", 14, "bold"), text_color=AZUL_MARINO).pack(pady=(20,10), anchor="w")
        
        # Encabezados
        hdr = ctk.CTkFrame(scroll, fg_color=AZUL_MARINO, height=35)
        hdr.pack(fill="x", pady=(0,5))
        
        for i, (h, w) in enumerate(zip(
            ["MATERIAL", "DIMENSIONES DE CORTE", "PIEZAS X TIRA", "TIRAS A CORTAR"],
            [0.4, 0.25, 0.15, 0.20]
        )):
            ctk.CTkLabel(hdr, text=h, font=("Arial", 10, "bold"), text_color=BLANCO).place(
                relx=sum([0.4, 0.25, 0.15, 0.20][:i]), rely=0, relwidth=w, relheight=1)
        
        self.componentes_frame = ctk.CTkScrollableFrame(scroll, height=200, 
                                                        border_width=2, border_color=AZUL_MARINO)
        self.componentes_frame.pack(fill="both", pady=5)
        
        btn_comp_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_comp_frame.pack(fill="x", pady=5)
        ctk.CTkButton(btn_comp_frame, text="+ Agregar Componente", 
                     fg_color=AZUL_MARINO, hover_color=ROJO_APT,
                     command=self.agregar_componente, width=180).pack(side="left")
        ctk.CTkButton(btn_comp_frame, text="🗑 Limpiar Componentes", 
                     fg_color="#888888", hover_color=ROJO_APT,
                     command=self.limpiar_componentes, width=180).pack(side="left", padx=10)

        # --- OBSERVACIONES ---
        ctk.CTkLabel(scroll, text="OBSERVACIONES:", 
                    font=("Arial", 12, "bold")).pack(pady=(15,0), anchor="w")
        self.txt_obs = ctk.CTkTextbox(scroll, height=100, border_width=1, border_color=AZUL_MARINO)
        self.txt_obs.pack(fill="x", pady=5)
        
        ctk.CTkLabel(scroll, 
                    text="Ingeniero de calidad y coordinador de fábrica deberán rectificar medidas de corte\n"
                         "Se determinan las piezas que se requiere cortar en base a la cantidad a fabricar\n"
                         "ESTANDAR: fabricación no urgente | PRIORITARIO: fabricación urgente", 
                    font=("Arial", 9), text_color="#666666", justify="left").pack(pady=5, anchor="w")

        # --- ELABORÓ ---
        ctk.CTkLabel(scroll, text="ELABORÓ:", font=("Arial", 12, "bold")).pack(pady=(15,0), anchor="w")
        elab = ctk.CTkFrame(scroll, fg_color="transparent")
        elab.pack(fill="x", pady=5)
        self.ent_elaboro_nombre = self.crear_campo(elab, "Nombre:", "Alvarez Cerecedo Johan Jafet", 300)
        self.ent_elaboro_cargo = self.crear_campo(elab, "Cargo:", "Ingeniero de Calidad", 300)

        # --- REVISIÓN ---
        ctk.CTkLabel(scroll, text="REVISIÓN 06:", font=("Arial", 12, "bold")).pack(pady=(15,0), anchor="w")
        ctk.CTkLabel(scroll, 
                    text="EMITE: INGENIERO DE CALIDAD | REVISA: COORDINADORA DE GESTIÓN DE CALIDAD | APRUEBA: DIRECTOR GENERAL",
                    font=("Arial", 9), text_color="#666666").pack(pady=2, anchor="w")
        
        rev_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        rev_frame.pack(fill="x", pady=5)
        ctk.CTkLabel(rev_frame, text="Fecha de Revisión:", font=("Arial", 11, "bold")).pack(side="left")
        self.lbl_fecha_revision = ctk.CTkLabel(rev_frame, text=datetime.now().strftime("%d/%m/%Y"),
                                              font=("Arial", 11), fg_color="#f0f0f0", corner_radius=5,
                                              width=200, height=28)
        self.lbl_fecha_revision.pack(side="left", padx=5)

        # --- BOTONES PRINCIPALES ---
        btns_frame = ctk.CTkFrame(self.tab_orden, fg_color="transparent")
        btns_frame.pack(pady=20)
        
        for texto, cmd, color in [
            ("📄 GENERAR PDF", self.generar_pdf, AZUL_MARINO),
            ("💾 GUARDAR ORDEN", self.procesar_orden, ROJO_APT),
            ("➡️ IR A LIBERACIONES", self.abrir_liberacion, "#666666")
        ]:
            ctk.CTkButton(btns_frame, text=texto, fg_color=color,
                         hover_color=ROJO_APT if color != ROJO_APT else AZUL_MARINO,
                         font=("Arial", 13, "bold"), command=cmd,
                         width=220, height=40).pack(side="left", padx=8)

    # ============================================================
    # LÓGICA DEL BUSCADOR / AUTO-LLENADO
    # ============================================================
    def on_producto_seleccionado(self, seleccion):
        """Se llama cuando el usuario cambia el combo"""
        self.cargar_producto()
    
    def cargar_producto(self):
        """Carga datos del producto seleccionado (igual que XLOOKUP del Excel)"""
        seleccion = self.combo_producto.get().strip()
        
        if not seleccion or seleccion == "Sin base de datos":
            return
        
        if seleccion not in self.base_datos:
            messagebox.showwarning("No encontrado", f"Producto no encontrado:\n{seleccion}")
            return
        
        prod = self.base_datos[seleccion]
        
        # --- Auto-llenar campos (como XLOOKUP) ---
        # Material
        self.ent_material.delete(0, "end")
        self.ent_material.insert(0, seleccion)
        
        # Clave
        self.ent_clave.delete(0, "end")
        self.ent_clave.insert(0, str(prod['clave']))
        
        # Limpiar componentes actuales y cargar los del producto
        self.limpiar_componentes()
        for comp in prod['componentes']:
            self.agregar_componente(
                material=comp['material'],
                dimensiones=comp['dimensiones'],
                piezas_tira=comp['piezas_tira']
            )
        
        # Observaciones
        self.txt_obs.delete("1.0", "end")
        if prod['observaciones']:
            self.txt_obs.insert("1.0", prod['observaciones'])
        
        if not prod['componentes']:
            messagebox.showinfo("Cargado", 
                            f"✓ Producto cargado: {seleccion}\n\n"
                            f"Clave: {prod['clave']}\n"
                            f"⚠ No tiene componentes en la base de datos.")
    
    # ============================================================
    # GESTIÓN DE COMPONENTES
    # ============================================================
    def agregar_componente(self, material="", dimensiones="", piezas_tira=""):
        """Agrega una fila de componente, opcionalmente con datos pre-llenados"""
        comp_frame = ctk.CTkFrame(self.componentes_frame, fg_color=BLANCO, 
                                border_width=1, border_color="#cccccc", height=40)
        comp_frame.pack(fill="x", pady=2, padx=5)
        comp_frame.pack_propagate(False)
        
        ent_mat = ctk.CTkEntry(comp_frame, placeholder_text="Material",
                            border_color=AZUL_MARINO, font=("Arial", 10))
        ent_mat.place(relx=0, rely=0.1, relwidth=0.38, relheight=0.8)
        if material:
            ent_mat.insert(0, material)
        
        ent_dim = ctk.CTkEntry(comp_frame, placeholder_text="1978 mm",
                            border_color=AZUL_MARINO, font=("Arial", 10))
        ent_dim.place(relx=0.4, rely=0.1, relwidth=0.23, relheight=0.8)
        if dimensiones:
            ent_dim.insert(0, dimensiones)
        
        ent_pzas = ctk.CTkEntry(comp_frame, placeholder_text="3",
                               border_color=AZUL_MARINO, font=("Arial", 10))
        ent_pzas.place(relx=0.65, rely=0.1, relwidth=0.13, relheight=0.8)
        if piezas_tira:
            ent_pzas.insert(0, str(piezas_tira))
        
        ent_tiras = ctk.CTkEntry(comp_frame, placeholder_text="100",
                                border_color=AZUL_MARINO, font=("Arial", 10))
        ent_tiras.place(relx=0.8, rely=0.1, relwidth=0.15, relheight=0.8)
        
        ctk.CTkButton(comp_frame, text="✕", width=25, height=25,
                     fg_color=ROJO_APT, hover_color="#a02020",
                     command=lambda: self.eliminar_componente(comp_frame)
                     ).place(relx=0.96, rely=0.15, relwidth=0.03, relheight=0.7)
        
        self.componentes.append({
            'frame': comp_frame, 'material': ent_mat,
            'dimensiones': ent_dim, 'piezas_tira': ent_pzas, 'tiras': ent_tiras
        })

    def eliminar_componente(self, frame):
        for i, c in enumerate(self.componentes):
            if c['frame'] == frame:
                c['frame'].destroy()
                self.componentes.pop(i)
                break
    
    def limpiar_componentes(self):
        """Elimina todos los componentes actuales"""
        for comp in self.componentes[:]:
            comp['frame'].destroy()
        self.componentes.clear()

    # ============================================================
    # HELPERS UI
    # ============================================================
    def crear_campo(self, parent, texto, placeholder, width=None):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(pady=4, fill="x", side="left", padx=5)
        ctk.CTkLabel(frame, text=texto, font=("Arial", 11, "bold")).pack(anchor="w")
        entry = ctk.CTkEntry(frame, placeholder_text=placeholder, border_color=AZUL_MARINO,
                            width=width if width else 200)
        entry.pack(fill="x")
        return entry

    def crear_combo(self, parent, texto, opciones):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(pady=4, fill="x")
        ctk.CTkLabel(frame, text=texto, font=("Arial", 11, "bold")).pack(anchor="w")
        combo = ctk.CTkComboBox(frame, values=opciones, border_color=AZUL_MARINO,
                               button_color=AZUL_MARINO, width=250)
        combo.set("ESTANDAR")
        combo.pack()
        return combo

    def validar_datos(self):
        for campo, nombre in [
            (self.ent_orden.get(), "Número de orden"),
            (self.ent_material.get(), "Material"),
            (self.ent_clave.get(), "Clave"),
            (self.ent_piezas_total.get(), "Piezas a fabricar")
        ]:
            if not campo.strip():
                messagebox.showerror("Error", f"{nombre} es obligatorio")
                return False
        return True

    # ============================================================
    # GUARDAR / PDF / LIBERACIONES
    # ============================================================
    def procesar_orden(self):
        if not self.validar_datos():
            return
        
        orden = {
            "numero_orden": self.ent_orden.get().strip(),
            "tipo": self.combo_tipo.get(),
            "fecha": self.lbl_fecha.cget("text"),
            "material": self.ent_material.get().strip(),
            "clave": self.ent_clave.get().strip(),
            "piezas_total": self.ent_piezas_total.get().strip(),
            "componentes": [{
                'material': c['material'].get(),
                'dimensiones': c['dimensiones'].get(),
                'piezas_tira': c['piezas_tira'].get(),
                'tiras': c['tiras'].get()
            } for c in self.componentes],
            "observaciones": self.txt_obs.get("1.0", "end-1c").strip(),
            "elaboro_nombre": self.ent_elaboro_nombre.get().strip(),
            "elaboro_cargo": self.ent_elaboro_cargo.get().strip(),
            "fecha_revision": self.lbl_fecha_revision.cget("text"),
            "fecha_creacion": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "liberado": False
        }
        
        self.ordenes.append(orden)
        self.guardar_ordenes()
        messagebox.showinfo("Éxito", 
                          f"✓ Orden {orden['numero_orden']} guardada.\n\n"
                          f"Material: {orden['material']}\n"
                          f"Cantidad: {orden['piezas_total']} piezas")

    def generar_pdf(self):
        if not self.validar_datos():
            return
        
        n_orden = self.ent_orden.get().strip()
        filename = f"pdfs_ordenes/Orden_{n_orden}_{datetime.now():%Y%m%d_%H%M%S}.pdf"
        
        doc = SimpleDocTemplate(filename, pagesize=letter,
                               topMargin=0.5*inch, bottomMargin=0.5*inch,
                               leftMargin=0.5*inch, rightMargin=0.5*inch)
        story = []
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle('T', parent=styles['Title'], fontSize=14,
                                    textColor=colors.HexColor(AZUL_MARINO), alignment=TA_CENTER)
        
        story.append(Paragraph("ANDAMIOS Y PROYECTOS TORRES S.A. DE C.V.", title_style))
        story.append(Paragraph("SISTEMA DE GESTIÓN DE CALIDAD ISO 9001:2015", styles['Normal']))
        story.append(Paragraph("ORDEN DE FABRICACIÓN - FIG03-05", title_style))
        story.append(Spacer(1, 0.2*inch))
        
        # Encabezado
        t = Table([[f"TIPO: {self.combo_tipo.get()}", f"ORDEN N°: {n_orden}",
                   f"FECHA: {self.lbl_fecha.cget('text')}"]],
                 colWidths=[2.5*inch, 2*inch, 2*inch])
        t.setStyle(TableStyle([
            ('GRID', (0,0), (-1,-1), 1, colors.black),
            ('BACKGROUND', (0,0), (-1,-1), colors.lightgrey),
            ('FONTNAME', (0,0), (-1,-1), 'Helvetica-Bold'),
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('FONTSIZE', (0,0), (-1,-1), 10),
        ]))
        story.append(t)
        story.append(Spacer(1, 0.15*inch))
        
        # Material
        story.append(Paragraph(f"<b>MATERIAL A FABRICAR:</b> {self.ent_material.get()}", styles['Normal']))
        t = Table([[f"CLAVE: {self.ent_clave.get()}", f"PIEZAS A FABRICAR: {self.ent_piezas_total.get()} Pzas"]],
                 colWidths=[3*inch, 3*inch])
        t.setStyle(TableStyle([
            ('GRID', (0,0), (-1,-1), 1, colors.black),
            ('FONTNAME', (0,0), (-1,-1), 'Helvetica-Bold'),
            ('FONTSIZE', (0,0), (-1,-1), 10),
        ]))
        story.append(t)
        story.append(Spacer(1, 0.15*inch))
        
        # Componentes
        if self.componentes:
            comp_data = [['MATERIAL', 'DIMENSIONES DE CORTE', 'PIEZAS X TIRA', 'TIRAS A CORTAR']]
            for c in self.componentes:
                comp_data.append([c['material'].get(), c['dimensiones'].get(),
                                  c['piezas_tira'].get(), c['tiras'].get()])
            
            t = Table(comp_data, colWidths=[2.5*inch, 2*inch, 1.25*inch, 1.25*inch])
            t.setStyle(TableStyle([
                ('GRID', (0,0), (-1,-1), 1, colors.black),
                ('BACKGROUND', (0,0), (-1,0), colors.HexColor(AZUL_MARINO)),
                ('TEXTCOLOR', (0,0), (-1,0), colors.white),
                ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
                ('FONTSIZE', (0,0), (-1,-1), 9),
                ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ]))
            story.append(t)
            story.append(Spacer(1, 0.15*inch))
        
        # Observaciones
        obs = self.txt_obs.get("1.0", "end-1c").strip()
        if obs:
            story.append(Paragraph(f"<b>OBSERVACIONES:</b> {obs}", styles['Normal']))
            story.append(Spacer(1, 0.1*inch))
        
        # Elaboró / Revisión
        story.append(Paragraph(f"<b>ELABORÓ:</b> {self.ent_elaboro_nombre.get()}", styles['Normal']))
        story.append(Paragraph(f"<b>CARGO:</b> {self.ent_elaboro_cargo.get()}", styles['Normal']))
        story.append(Spacer(1, 0.1*inch))
        story.append(Paragraph("<b>REVISIÓN 06</b> | EMITE: INGENIERÍA | REVISA: COORDINADORA CALIDAD | APRUEBA: DIRECTOR GENERAL", styles['Normal']))
        story.append(Paragraph(f"Fecha: {self.lbl_fecha_revision.cget('text')}", styles['Normal']))
        
        doc.build(story)
        messagebox.showinfo("PDF Generado", f"✓ Generado:\n{filename}")
        self.abrir_archivo(filename)

    def abrir_archivo(self, path):
        if platform.system() == 'Windows':
            os.startfile(path)
        elif platform.system() == 'Darwin':
            os.system(f'open "{path}"')
        else:
            os.system(f'xdg-open "{path}"')

    def guardar_ordenes(self):
        try:
            with open("ordenes_apt/ordenes.json", 'w', encoding='utf-8') as f:
                json.dump(self.ordenes, f, ensure_ascii=False, indent=4)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar: {str(e)}")

    def cargar_ordenes(self):
        try:
            archivo = Path("ordenes_apt/ordenes.json")
            if archivo.exists():
                with open(archivo, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except:
            pass
        return []

    def abrir_liberacion(self):
        for archivo in [
            "sistema_liberaciones_integrado_1.py",
            "sistema_liberaciones_integrado.py",
            "liberacion_compacta_1.py",
            "liberacion_compacta.py"
        ]:
            if Path(archivo).exists():
                try:
                    subprocess.Popen([sys.executable, archivo])
                    return
                except Exception as e:
                    messagebox.showerror("Error", f"No se pudo abrir: {str(e)}")
                    return
        messagebox.showerror("Error", 
                           "No se encontró el sistema de liberaciones.\n\n"
                           "Archivos buscados:\n"
                           "- sistema_liberaciones_integrado_1.py\n"
                           "- sistema_liberaciones_integrado.py\n\n"
                           "Asegúrate de tener uno de estos archivos\n"
                           "en la misma carpeta.")

if __name__ == "__main__":
    app = AppAndamios()
    app.mainloop()
