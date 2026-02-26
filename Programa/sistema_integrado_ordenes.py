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
from reportlab.lib.enums import TA_CENTER, TA_LEFT
import openpyxl

# ============================================================
# COLORES CORPORATIVOS
# ============================================================
AZUL_MARINO = "#1a2b4c"
ROJO_APT    = "#c83232"
BLANCO      = "#ffffff"

# ============================================================
# CARGAR BASE DE DATOS DESDE EL EXCEL
# ============================================================
def cargar_base_datos():
    """Lee la hoja 'basededatos' del Excel y devuelve un dict indexado por descripción"""
    rutas_excel = [
        "Programa\\FIG03-05 Orden de Fabricación.xlsx",
        "base_datos_apt.xlsx",
    ]
    for ruta in rutas_excel:
        if Path(ruta).exists():
            try:
                wb = openpyxl.load_workbook(ruta, data_only=True)
                ws = wb['basededatos']
                productos = {}
                for row in ws.iter_rows(min_row=2, values_only=True):
                    if not row[2]:
                        continue
                    descripcion = str(row[2]).strip()
                    productos[descripcion] = {
                        'clave': row[1] if row[1] else '',
                        'componentes': [],
                        'observaciones': str(row[25]).strip() if row[25] and str(row[25]) != '#VALUE!' else ''
                    }
                    for i in range(7):
                        base = 3 + (i * 3)
                        if base + 2 < len(row):
                            mat = row[base]; dim = row[base + 1]; pzas = row[base + 2]
                            if mat and str(mat).strip() not in ('-', '', 'None'):
                                productos[descripcion]['componentes'].append({
                                    'material':    str(mat).strip(),
                                    'dimensiones': str(dim).strip() if dim and str(dim) != '-' else '',
                                    'piezas_tira': str(pzas).strip() if pzas and str(pzas) not in ('-', 'None') else ''
                                })
                print(f"✓ Base de datos cargada: {len(productos)} productos desde '{ruta}'")
                return productos
            except Exception as e:
                print(f"Error leyendo {ruta}: {e}")
    print("⚠ No se encontró el Excel. Iniciando sin base de datos.")
    return {}


# ============================================================
# APLICACIÓN PRINCIPAL
# ============================================================
class AppAndamios(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Sistema APT - Control de Producción")
        self.geometry("1000x900")
        self.configure(fg_color=BLANCO)
        ctk.set_appearance_mode("light")

        for folder in ["ordenes_apt", "pdfs_ordenes", "liberaciones_apt"]:
            Path(folder).mkdir(exist_ok=True)

        self.ordenes         = self.cargar_json("ordenes_apt/ordenes.json")
        self.lib1_data       = self.cargar_json("liberaciones_apt/liberaciones1.json")
        self.componentes     = []
        self.partidas_lib1   = []

        self.base_datos      = cargar_base_datos()
        self.lista_productos = sorted(self.base_datos.keys())

        # ── Header ────────────────────────────────────────────
        header = ctk.CTkFrame(self, height=80, fg_color=AZUL_MARINO, corner_radius=0)
        header.pack(fill="x", side="top")
        ctk.CTkLabel(header, text="ANDAMIOS Y PROYECTOS TORRES S.A. DE C.V.",
                     font=("Arial", 22, "bold"), text_color=BLANCO).pack(pady=20)

        # ── Tabs ──────────────────────────────────────────────
        self.tabview = ctk.CTkTabview(self, segmented_button_selected_color=ROJO_APT)
        self.tabview.pack(padx=20, pady=10, fill="both", expand=True)

        self.tab_lib1  = self.tabview.add("📦 Liberación 1")
        self.tab_orden = self.tabview.add("Orden de Fabricación")

        self.setup_liberacion1_tab()
        self.setup_orden_tab()

    # ══════════════════════════════════════════════════════════
    #  TAB LIBERACIÓN 1  ─  FIG01-00
    # ══════════════════════════════════════════════════════════
    def setup_liberacion1_tab(self):
        # Título
        titulo_frame = ctk.CTkFrame(self.tab_lib1, fg_color=AZUL_MARINO, corner_radius=8)
        titulo_frame.pack(fill="x", padx=10, pady=(10, 5))
        ctk.CTkLabel(titulo_frame, text="CONTROL DE LIBERACIÓN 1  •  FIG01-00",
                     font=("Arial", 16, "bold"), text_color=BLANCO).pack(side="left", padx=15, pady=8)
        ctk.CTkLabel(titulo_frame, text="SISTEMA DE GESTIÓN DE CALIDAD ISO 9001:2015",
                     font=("Arial", 10), text_color="#aabbcc").pack(side="right", padx=15)

        scroll = ctk.CTkScrollableFrame(self.tab_lib1, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=15, pady=5)

        # ── Folio + Nivel de Inspección ───────────────────────
        fila1 = ctk.CTkFrame(scroll, fg_color="transparent")
        fila1.pack(fill="x", pady=8)

        folio_box = ctk.CTkFrame(fila1, fg_color="#f0f0f0", border_width=2,
                                  border_color=AZUL_MARINO, corner_radius=6)
        folio_box.pack(side="left", padx=(0, 20), ipadx=10, ipady=6)
        ctk.CTkLabel(folio_box, text="FOLIO:", font=("Arial", 12, "bold"),
                     text_color=AZUL_MARINO).pack(side="left", padx=(10, 5))
        self.lib1_folio = ctk.CTkEntry(folio_box, width=100, font=("Arial", 14, "bold"),
                                        border_color=AZUL_MARINO)
        self.lib1_folio.pack(side="left", padx=5)

        nivel_box = ctk.CTkFrame(fila1, fg_color="#f0f0f0", border_width=2,
                                   border_color=AZUL_MARINO, corner_radius=6)
        nivel_box.pack(side="left", fill="x", expand=True, ipadx=10, ipady=6)
        ctk.CTkLabel(nivel_box, text="Nivel General de Inspección:",
                     font=("Arial", 11, "bold"), text_color=AZUL_MARINO).pack(anchor="w", padx=10)
        niveles_frame = ctk.CTkFrame(nivel_box, fg_color="transparent")
        niveles_frame.pack(anchor="w", padx=10)
        self.lib1_nivel = ctk.StringVar(value="Normal")
        for opcion in ["Reducido", "Normal", "Riguroso"]:
            ctk.CTkRadioButton(niveles_frame, text=opcion, variable=self.lib1_nivel,
                                value=opcion, font=("Arial", 11),
                                fg_color=ROJO_APT, border_color=AZUL_MARINO).pack(side="left", padx=10)
        ctk.CTkLabel(nivel_box, text="Nivel de Calidad Aceptable (NCA): 4.0%",
                     font=("Arial", 10), text_color="#555555").pack(anchor="w", padx=10, pady=(2, 4))

        # ── Fecha ─────────────────────────────────────────────
        fecha_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        fecha_frame.pack(fill="x", pady=4)
        ctk.CTkLabel(fecha_frame, text="Fecha:", font=("Arial", 11, "bold")).pack(side="left")
        self.lib1_fecha = ctk.CTkLabel(fecha_frame, text=datetime.now().strftime("%d/%m/%Y"),
                                        font=("Arial", 12), fg_color="#f0f0f0",
                                        corner_radius=5, width=150, height=28)
        self.lib1_fecha.pack(side="left", padx=10)

        # ── Encabezado tabla ───────────────────────────────────
        ctk.CTkLabel(scroll, text="PARTIDAS DE MATERIALES",
                     font=("Arial", 13, "bold"), text_color=AZUL_MARINO).pack(pady=(15, 5), anchor="w")

        hdr = ctk.CTkFrame(scroll, fg_color=AZUL_MARINO, height=38, corner_radius=6)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        cols = [
            ("#", 0.05), ("MATERIALES", 0.30), ("TOTAL PZAS", 0.10),
            ("PZAS MUESTREO", 0.12), ("OBSERVACIONES", 0.26),
            ("FACTURA N°", 0.10), ("LIBERADO", 0.07)
        ]
        x = 0
        for titulo, ancho in cols:
            ctk.CTkLabel(hdr, text=titulo, font=("Arial", 9, "bold"),
                         text_color=BLANCO).place(relx=x, rely=0, relwidth=ancho, relheight=1)
            x += ancho

        self.lib1_partidas_frame = ctk.CTkScrollableFrame(scroll, height=220,
                                                            border_width=2, border_color=AZUL_MARINO)
        self.lib1_partidas_frame.pack(fill="both", pady=5)

        btn_row = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_row.pack(fill="x", pady=4)
        ctk.CTkButton(btn_row, text="+ Agregar Partida", fg_color=AZUL_MARINO,
                      hover_color=ROJO_APT, command=self.agregar_partida_lib1,
                      width=180).pack(side="left")
        ctk.CTkButton(btn_row, text="🗑 Limpiar", fg_color="#888888",
                      hover_color=ROJO_APT, command=self.limpiar_partidas_lib1,
                      width=130).pack(side="left", padx=10)

        # ── Firma ─────────────────────────────────────────────
        firma_box = ctk.CTkFrame(scroll, fg_color="#f0f0f0", border_width=1,
                                  border_color="#cccccc", corner_radius=6)
        firma_box.pack(fill="x", pady=12, padx=20)
        ctk.CTkLabel(firma_box, text="Nombre y firma de quien revisa:",
                     font=("Arial", 11, "bold")).pack(anchor="w", padx=15, pady=(8, 0))
        firma_inner = ctk.CTkFrame(firma_box, fg_color="transparent")
        firma_inner.pack(fill="x", padx=15, pady=8)
        self.lib1_revisor_nombre = self.crear_campo(firma_inner, "Nombre:",
                                                     "Ing. Alvarez Cerecedo Johan Jafet", 350)
        self.lib1_revisor_cargo  = self.crear_campo(firma_inner, "Cargo:",
                                                     "Inspector de Calidad", 250)

        # ── Footer revisión ───────────────────────────────────
        footer = ctk.CTkFrame(scroll, fg_color=AZUL_MARINO, corner_radius=6)
        footer.pack(fill="x", pady=(5, 10))
        ctk.CTkLabel(footer,
                     text="REVISIÓN 00  |  EMITE: INSPECTOR DE CALIDAD  |  "
                          "REVISA: COORDINADORA DE GESTIÓN DE CALIDAD  |  APRUEBA: DIRECTOR GENERAL",
                     font=("Arial", 9), text_color="#aabbcc").pack(pady=6)

        # ── Botones principales lib1 ───────────────────────────
        btns = ctk.CTkFrame(self.tab_lib1, fg_color="transparent")
        btns.pack(pady=12)
        ctk.CTkButton(btns, text="📄 GENERAR PDF LIB-1",
                      fg_color=AZUL_MARINO, hover_color=ROJO_APT,
                      font=("Arial", 13, "bold"), command=self.generar_pdf_lib1,
                      width=230, height=42).pack(side="left", padx=8)
        ctk.CTkButton(btns, text="💾 GUARDAR LIB-1",
                      fg_color=ROJO_APT, hover_color=AZUL_MARINO,
                      font=("Arial", 13, "bold"), command=self.guardar_lib1,
                      width=200, height=42).pack(side="left", padx=8)
        ctk.CTkButton(btns, text="➡️ IR A ORDEN DE FAB.",
                      fg_color="#666666", hover_color=AZUL_MARINO,
                      font=("Arial", 13, "bold"),
                      command=lambda: self.tabview.set("Orden de Fabricación"),
                      width=220, height=42).pack(side="left", padx=8)

    # ── Filas dinámicas partidas lib1 ─────────────────────────
    def agregar_partida_lib1(self, material="", total="", muestreo="",
                              obs="", factura="", liberado=False):
        num = len(self.partidas_lib1) + 1
        row = ctk.CTkFrame(self.lib1_partidas_frame, fg_color=BLANCO,
                           border_width=1, border_color="#dddddd", height=40)
        row.pack(fill="x", pady=2, padx=3)
        row.pack_propagate(False)

        ctk.CTkLabel(row, text=str(num), font=("Arial", 10, "bold"),
                     text_color=AZUL_MARINO).place(relx=0, rely=0.1, relwidth=0.05, relheight=0.8)

        ent_mat = ctk.CTkEntry(row, font=("Arial", 10), border_color=AZUL_MARINO,
                               placeholder_text="Material")
        ent_mat.place(relx=0.05, rely=0.1, relwidth=0.29, relheight=0.8)
        if material: ent_mat.insert(0, material)

        ent_tot = ctk.CTkEntry(row, font=("Arial", 10), border_color=AZUL_MARINO,
                               placeholder_text="0")
        ent_tot.place(relx=0.35, rely=0.1, relwidth=0.09, relheight=0.8)
        if total: ent_tot.insert(0, total)

        ent_mue = ctk.CTkEntry(row, font=("Arial", 10), border_color=AZUL_MARINO,
                               placeholder_text="0")
        ent_mue.place(relx=0.45, rely=0.1, relwidth=0.11, relheight=0.8)
        if muestreo: ent_mue.insert(0, muestreo)

        ent_obs = ctk.CTkEntry(row, font=("Arial", 10), border_color=AZUL_MARINO,
                               placeholder_text="Observaciones")
        ent_obs.place(relx=0.57, rely=0.1, relwidth=0.25, relheight=0.8)
        if obs: ent_obs.insert(0, obs)

        ent_fac = ctk.CTkEntry(row, font=("Arial", 10), border_color=AZUL_MARINO,
                               placeholder_text="Factura")
        ent_fac.place(relx=0.83, rely=0.1, relwidth=0.09, relheight=0.8)
        if factura: ent_fac.insert(0, factura)

        var_lib = ctk.BooleanVar(value=liberado)
        ctk.CTkCheckBox(row, text="", variable=var_lib, width=20,
                        fg_color=ROJO_APT, border_color=AZUL_MARINO
                        ).place(relx=0.93, rely=0.15, relwidth=0.04, relheight=0.7)

        ctk.CTkButton(row, text="✕", width=22, height=22,
                      fg_color=ROJO_APT, hover_color="#a02020",
                      command=lambda r=row: self.eliminar_partida_lib1(r)
                      ).place(relx=0.97, rely=0.15, relwidth=0.03, relheight=0.7)

        self.partidas_lib1.append({
            'frame': row, 'material': ent_mat, 'total': ent_tot,
            'muestreo': ent_mue, 'obs': ent_obs, 'factura': ent_fac, 'liberado': var_lib
        })

    def eliminar_partida_lib1(self, frame):
        for i, p in enumerate(self.partidas_lib1):
            if p['frame'] == frame:
                p['frame'].destroy(); self.partidas_lib1.pop(i); break

    def limpiar_partidas_lib1(self):
        for p in self.partidas_lib1[:]: p['frame'].destroy()
        self.partidas_lib1.clear()

    def guardar_lib1(self):
        folio = self.lib1_folio.get().strip()
        if not folio:
            messagebox.showerror("Error", "El folio es obligatorio"); return
        registro = {
            "folio": folio,
            "nivel_inspeccion": self.lib1_nivel.get(),
            "fecha": self.lib1_fecha.cget("text"),
            "revisor_nombre": self.lib1_revisor_nombre.get().strip(),
            "revisor_cargo":  self.lib1_revisor_cargo.get().strip(),
            "partidas": [{
                'material': p['material'].get(), 'total': p['total'].get(),
                'muestreo': p['muestreo'].get(), 'obs': p['obs'].get(),
                'factura': p['factura'].get(),   'liberado': p['liberado'].get()
            } for p in self.partidas_lib1],
            "fecha_creacion": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        self.lib1_data.append(registro)
        self.guardar_json("liberaciones_apt/liberaciones1.json", self.lib1_data)
        messagebox.showinfo("✓ Guardado", f"Liberación 1 guardada\nFolio: {folio}")

    def generar_pdf_lib1(self):
        folio = self.lib1_folio.get().strip()
        if not folio:
            messagebox.showerror("Error", "El folio es obligatorio"); return

        filename = f"pdfs_ordenes/Lib1_{folio}_{datetime.now():%Y%m%d_%H%M%S}.pdf"
        doc = SimpleDocTemplate(filename, pagesize=letter,
                                topMargin=0.5*inch, bottomMargin=0.5*inch,
                                leftMargin=0.5*inch, rightMargin=0.5*inch)
        story  = []
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle('T', parent=styles['Title'], fontSize=13,
                                     textColor=colors.HexColor(AZUL_MARINO), alignment=TA_CENTER)
        sub_style   = ParagraphStyle('S', parent=styles['Normal'], fontSize=9,
                                     textColor=colors.HexColor(AZUL_MARINO), alignment=TA_CENTER)
        bold_style  = ParagraphStyle('B', parent=styles['Normal'],
                                     fontName='Helvetica-Bold', fontSize=10)

        # Encabezado
        hdr_data = [[
            Paragraph("<b>ANDAMIOS Y PROYECTOS TORRES S.A. DE C.V.</b>", title_style),
            Paragraph("SISTEMA DE GESTIÓN DE CALIDAD ISO 9001:2015<br/>"
                      "<b>CONTROL DE LIBERACIÓN 1</b>", sub_style),
            Paragraph("<b>FIG01-00</b><br/>PÁGINA 1", sub_style)
        ]]
        t_hdr = Table(hdr_data, colWidths=[2.8*inch, 3.2*inch, 1.5*inch])
        t_hdr.setStyle(TableStyle([
            ('GRID',        (0,0), (-1,-1), 1, colors.black),
            ('VALIGN',      (0,0), (-1,-1), 'MIDDLE'),
            ('BACKGROUND',  (0,0), (-1,-1), colors.HexColor("#e8edf5")),
            ('TOPPADDING',  (0,0), (-1,-1), 6),
            ('BOTTOMPADDING',(0,0),(-1,-1), 6),
        ]))
        story.append(t_hdr)
        story.append(Spacer(1, 0.15*inch))

        nivel = self.lib1_nivel.get()
        t_info = Table([[
            Paragraph(f"<b>Folio: {folio}</b>", bold_style),
            Paragraph(
                f"Nivel General de Inspección:<br/>"
                f"Reducido [{'X' if nivel=='Reducido' else ' '}]  &nbsp;"
                f"Normal [{'X' if nivel=='Normal' else ' '}]  &nbsp;"
                f"Riguroso [{'X' if nivel=='Riguroso' else ' '}]<br/>"
                f"<i>Nivel de Calidad Aceptable (NCA): 4.0%</i>",
                styles['Normal']
            ),
            Paragraph(f"<b>Fecha:</b> {self.lib1_fecha.cget('text')}", styles['Normal'])
        ]], colWidths=[1.5*inch, 4*inch, 2*inch])
        t_info.setStyle(TableStyle([
            ('GRID',         (0,0), (-1,-1), 1, colors.black),
            ('VALIGN',       (0,0), (-1,-1), 'MIDDLE'),
            ('TOPPADDING',   (0,0), (-1,-1), 6),
            ('BOTTOMPADDING',(0,0), (-1,-1), 6),
        ]))
        story.append(t_info)
        story.append(Spacer(1, 0.2*inch))

        # Tabla partidas
        tbl_data = [['PARTIDA', 'MATERIALES', 'TOTAL\nPZAS', 'PZAS\nMUESTREO',
                     'OBSERVACIONES', 'FACTURA\nN°', 'LIBERADO']]
        for i, p in enumerate(self.partidas_lib1, 1):
            tbl_data.append([
                str(i), p['material'].get(), p['total'].get(), p['muestreo'].get(),
                p['obs'].get(), p['factura'].get(), "✓" if p['liberado'].get() else ""
            ])
        while len(tbl_data) < 9:
            tbl_data.append(['', '', '', '', '', '', ''])

        t_part = Table(tbl_data, colWidths=[0.55*inch, 2.2*inch, 0.65*inch,
                                             0.75*inch, 2.2*inch, 0.75*inch, 0.6*inch])
        t_part.setStyle(TableStyle([
            ('GRID',         (0,0), (-1,-1), 0.8, colors.black),
            ('BACKGROUND',   (0,0), (-1,0),  colors.HexColor(AZUL_MARINO)),
            ('TEXTCOLOR',    (0,0), (-1,0),  colors.white),
            ('FONTNAME',     (0,0), (-1,0),  'Helvetica-Bold'),
            ('FONTSIZE',     (0,0), (-1,-1), 9),
            ('ALIGN',        (0,0), (-1,-1), 'CENTER'),
            ('VALIGN',       (0,0), (-1,-1), 'MIDDLE'),
            ('ROWBACKGROUNDS',(0,1),(-1,-1), [BLANCO, "#f5f7fa"]),
            ('TOPPADDING',   (0,0), (-1,-1), 5),
            ('BOTTOMPADDING',(0,0), (-1,-1), 5),
        ]))
        story.append(t_part)
        story.append(Spacer(1, 0.35*inch))

        firma_style = ParagraphStyle('F', parent=styles['Normal'],
                                     alignment=TA_CENTER, fontSize=10)
        story.append(Paragraph(
            f"<b>{self.lib1_revisor_nombre.get()}</b><br/>{self.lib1_revisor_cargo.get()}",
            firma_style))
        story.append(Spacer(1, 0.05*inch))
        story.append(Paragraph("Nombre y firma de quien revisa", sub_style))
        story.append(Spacer(1, 0.25*inch))

        t_rev = Table([[
            Paragraph("<b>REVISIÓN 00</b>", styles['Normal']),
            Paragraph("EMITE: INSPECTOR DE CALIDAD", styles['Normal']),
            Paragraph("REVISA: COORDINADORA DE GESTIÓN DE CALIDAD", styles['Normal']),
            Paragraph("APRUEBA: DIRECTOR GENERAL", styles['Normal'])
        ]], colWidths=[1.2*inch, 2*inch, 2.8*inch, 1.5*inch])
        t_rev.setStyle(TableStyle([
            ('GRID',         (0,0), (-1,-1), 0.8, colors.black),
            ('FONTSIZE',     (0,0), (-1,-1), 8),
            ('BACKGROUND',   (0,0), (0,-1),  colors.lightgrey),
            ('ALIGN',        (0,0), (-1,-1), 'CENTER'),
            ('VALIGN',       (0,0), (-1,-1), 'MIDDLE'),
            ('TOPPADDING',   (0,0), (-1,-1), 5),
            ('BOTTOMPADDING',(0,0), (-1,-1), 5),
        ]))
        story.append(t_rev)
        doc.build(story)
        messagebox.showinfo("PDF Generado", f"✓ Guardado:\n{filename}")
        self.abrir_archivo(filename)

    # ══════════════════════════════════════════════════════════
    #  TAB ORDEN DE FABRICACIÓN  ─  FIG03-05
    #  Diseño original del usuario, sin modificaciones
    # ══════════════════════════════════════════════════════════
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

        # --- BUSCADOR DE PRODUCTO ---
        ctk.CTkLabel(scroll, text="BUSCAR PRODUCTO",
                     font=("Arial", 14, "bold"), text_color=AZUL_MARINO).pack(pady=(15, 5), anchor="w")

        buscar_frame = ctk.CTkFrame(scroll, fg_color="#f8f8f8",
                                     border_width=2, border_color=AZUL_MARINO)
        buscar_frame.pack(fill="x", pady=5)

        ctk.CTkLabel(buscar_frame, text="Seleccionar Producto:",
                     font=("Arial", 11, "bold")).pack(anchor="w", padx=10, pady=(8, 0))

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
                      command=self.cargar_producto, width=280, height=32
                      ).pack(padx=10, pady=(0, 10))

        # --- MATERIAL A FABRICAR ---
        ctk.CTkLabel(scroll, text="MATERIAL A FABRICAR",
                     font=("Arial", 14, "bold"), text_color=AZUL_MARINO).pack(pady=(15, 5), anchor="w")

        self.ent_material = ctk.CTkEntry(scroll, placeholder_text="Nombre del producto",
                                         border_color=AZUL_MARINO, height=35, font=("Arial", 12))
        self.ent_material.pack(fill="x", pady=5)

        mat_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        mat_frame.pack(fill="x", pady=5)
        self.ent_clave        = self.crear_campo(mat_frame, "Clave:", "179", 150)
        self.ent_piezas_total = self.crear_campo(mat_frame, "Piezas a Fabricar:", "300", 150)

        # --- TABLA DE COMPONENTES ---
        ctk.CTkLabel(scroll, text="COMPONENTES",
                     font=("Arial", 14, "bold"), text_color=AZUL_MARINO).pack(pady=(20, 10), anchor="w")

        hdr = ctk.CTkFrame(scroll, fg_color=AZUL_MARINO, height=35)
        hdr.pack(fill="x", pady=(0, 5))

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
                     font=("Arial", 12, "bold")).pack(pady=(15, 0), anchor="w")
        self.txt_obs = ctk.CTkTextbox(scroll, height=100, border_width=1, border_color=AZUL_MARINO)
        self.txt_obs.pack(fill="x", pady=5)

        ctk.CTkLabel(scroll,
                     text="Ingeniero de calidad y coordinador de fábrica deberán rectificar medidas de corte\n"
                          "Se determinan las piezas que se requiere cortar en base a la cantidad a fabricar\n"
                          "ESTANDAR: fabricación no urgente | PRIORITARIO: fabricación urgente",
                     font=("Arial", 9), text_color="#666666", justify="left").pack(pady=5, anchor="w")

        # --- ELABORÓ ---
        ctk.CTkLabel(scroll, text="ELABORÓ:", font=("Arial", 12, "bold")).pack(pady=(15, 0), anchor="w")
        elab = ctk.CTkFrame(scroll, fg_color="transparent")
        elab.pack(fill="x", pady=5)
        self.ent_elaboro_nombre = self.crear_campo(elab, "Nombre:", "Alvarez Cerecedo Johan Jafet", 300)
        self.ent_elaboro_cargo  = self.crear_campo(elab, "Cargo:", "Ingeniero de Calidad", 300)

        # --- REVISIÓN ---
        ctk.CTkLabel(scroll, text="REVISIÓN 06:", font=("Arial", 12, "bold")).pack(pady=(15, 0), anchor="w")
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
            ("📄 GENERAR PDF",       self.generar_pdf,      AZUL_MARINO),
            ("💾 GUARDAR ORDEN",     self.procesar_orden,   ROJO_APT),
            ("➡️ IR A LIBERACIONES", self.abrir_liberacion, "#666666")
        ]:
            ctk.CTkButton(btns_frame, text=texto, fg_color=color,
                          hover_color=ROJO_APT if color != ROJO_APT else AZUL_MARINO,
                          font=("Arial", 13, "bold"), command=cmd,
                          width=220, height=40).pack(side="left", padx=8)

    # ══════════════════════════════════════════════════════════
    #  LÓGICA BUSCADOR / AUTO-LLENADO
    # ══════════════════════════════════════════════════════════
    def on_producto_seleccionado(self, seleccion):
        self.cargar_producto()

    def cargar_producto(self):
        seleccion = self.combo_producto.get().strip()
        if not seleccion or seleccion == "Sin base de datos":
            return
        if seleccion not in self.base_datos:
            messagebox.showwarning("No encontrado", f"Producto no encontrado:\n{seleccion}")
            return
        prod = self.base_datos[seleccion]
        self.ent_material.delete(0, "end")
        self.ent_material.insert(0, seleccion)
        self.ent_clave.delete(0, "end")
        self.ent_clave.insert(0, str(prod['clave']))
        self.limpiar_componentes()
        for comp in prod['componentes']:
            self.agregar_componente(
                material=comp['material'],
                dimensiones=comp['dimensiones'],
                piezas_tira=comp['piezas_tira']
            )
        self.txt_obs.delete("1.0", "end")
        if prod['observaciones']:
            self.txt_obs.insert("1.0", prod['observaciones'])
        if not prod['componentes']:
            messagebox.showinfo("Cargado",
                                f"✓ Producto cargado: {seleccion}\n\n"
                                f"Clave: {prod['clave']}\n"
                                f"⚠ No tiene componentes en la base de datos.")

    # ══════════════════════════════════════════════════════════
    #  GESTIÓN DE COMPONENTES (ORDEN)
    # ══════════════════════════════════════════════════════════
    def agregar_componente(self, material="", dimensiones="", piezas_tira=""):
        comp_frame = ctk.CTkFrame(self.componentes_frame, fg_color=BLANCO,
                                  border_width=1, border_color="#cccccc", height=40)
        comp_frame.pack(fill="x", pady=2, padx=5)
        comp_frame.pack_propagate(False)

        ent_mat = ctk.CTkEntry(comp_frame, placeholder_text="Material",
                               border_color=AZUL_MARINO, font=("Arial", 10))
        ent_mat.place(relx=0, rely=0.1, relwidth=0.38, relheight=0.8)
        if material: ent_mat.insert(0, material)

        ent_dim = ctk.CTkEntry(comp_frame, placeholder_text="1978 mm",
                               border_color=AZUL_MARINO, font=("Arial", 10))
        ent_dim.place(relx=0.4, rely=0.1, relwidth=0.23, relheight=0.8)
        if dimensiones: ent_dim.insert(0, dimensiones)

        ent_pzas = ctk.CTkEntry(comp_frame, placeholder_text="3",
                                border_color=AZUL_MARINO, font=("Arial", 10))
        ent_pzas.place(relx=0.65, rely=0.1, relwidth=0.13, relheight=0.8)
        if piezas_tira: ent_pzas.insert(0, str(piezas_tira))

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
                c['frame'].destroy(); self.componentes.pop(i); break

    def limpiar_componentes(self):
        for comp in self.componentes[:]: comp['frame'].destroy()
        self.componentes.clear()

    # ══════════════════════════════════════════════════════════
    #  HELPERS UI
    # ══════════════════════════════════════════════════════════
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
            (self.ent_orden.get(),       "Número de orden"),
            (self.ent_material.get(),    "Material"),
            (self.ent_clave.get(),       "Clave"),
            (self.ent_piezas_total.get(),"Piezas a fabricar")
        ]:
            if not campo.strip():
                messagebox.showerror("Error", f"{nombre} es obligatorio")
                return False
        return True

    # ══════════════════════════════════════════════════════════
    #  GUARDAR / PDF  ORDEN
    # ══════════════════════════════════════════════════════════
    def procesar_orden(self):
        if not self.validar_datos(): return
        orden = {
            "numero_orden":  self.ent_orden.get().strip(),
            "tipo":          self.combo_tipo.get(),
            "fecha":         self.lbl_fecha.cget("text"),
            "material":      self.ent_material.get().strip(),
            "clave":         self.ent_clave.get().strip(),
            "piezas_total":  self.ent_piezas_total.get().strip(),
            "componentes": [{
                'material':    c['material'].get(),
                'dimensiones': c['dimensiones'].get(),
                'piezas_tira': c['piezas_tira'].get(),
                'tiras':       c['tiras'].get()
            } for c in self.componentes],
            "observaciones":    self.txt_obs.get("1.0", "end-1c").strip(),
            "elaboro_nombre":   self.ent_elaboro_nombre.get().strip(),
            "elaboro_cargo":    self.ent_elaboro_cargo.get().strip(),
            "fecha_revision":   self.lbl_fecha_revision.cget("text"),
            "fecha_creacion":   datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "liberado": False
        }
        self.ordenes.append(orden)
        self.guardar_json("ordenes_apt/ordenes.json", self.ordenes)
        messagebox.showinfo("Éxito",
                            f"✓ Orden {orden['numero_orden']} guardada.\n\n"
                            f"Material: {orden['material']}\n"
                            f"Cantidad: {orden['piezas_total']} piezas")

    def generar_pdf(self):
        if not self.validar_datos(): return
        n_orden  = self.ent_orden.get().strip()
        filename = f"pdfs_ordenes/Orden_{n_orden}_{datetime.now():%Y%m%d_%H%M%S}.pdf"
        doc = SimpleDocTemplate(filename, pagesize=letter,
                                topMargin=0.5*inch, bottomMargin=0.5*inch,
                                leftMargin=0.5*inch, rightMargin=0.5*inch)
        story  = []
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle('T', parent=styles['Title'], fontSize=14,
                                     textColor=colors.HexColor(AZUL_MARINO), alignment=TA_CENTER)

        story.append(Paragraph("ANDAMIOS Y PROYECTOS TORRES S.A. DE C.V.", title_style))
        story.append(Paragraph("SISTEMA DE GESTIÓN DE CALIDAD ISO 9001:2015", styles['Normal']))
        story.append(Paragraph("ORDEN DE FABRICACIÓN - FIG03-05", title_style))
        story.append(Spacer(1, 0.2*inch))

        t = Table([[f"TIPO: {self.combo_tipo.get()}", f"ORDEN N°: {n_orden}",
                    f"FECHA: {self.lbl_fecha.cget('text')}"]],
                  colWidths=[2.5*inch, 2*inch, 2*inch])
        t.setStyle(TableStyle([
            ('GRID',       (0,0), (-1,-1), 1, colors.black),
            ('BACKGROUND', (0,0), (-1,-1), colors.lightgrey),
            ('FONTNAME',   (0,0), (-1,-1), 'Helvetica-Bold'),
            ('ALIGN',      (0,0), (-1,-1), 'CENTER'),
            ('FONTSIZE',   (0,0), (-1,-1), 10),
        ]))
        story.append(t)
        story.append(Spacer(1, 0.15*inch))

        story.append(Paragraph(f"<b>MATERIAL A FABRICAR:</b> {self.ent_material.get()}", styles['Normal']))
        t = Table([[f"CLAVE: {self.ent_clave.get()}",
                    f"PIEZAS A FABRICAR: {self.ent_piezas_total.get()} Pzas"]],
                  colWidths=[3*inch, 3*inch])
        t.setStyle(TableStyle([
            ('GRID',     (0,0), (-1,-1), 1, colors.black),
            ('FONTNAME', (0,0), (-1,-1), 'Helvetica-Bold'),
            ('FONTSIZE', (0,0), (-1,-1), 10),
        ]))
        story.append(t)
        story.append(Spacer(1, 0.15*inch))

        if self.componentes:
            comp_data = [['MATERIAL', 'DIMENSIONES DE CORTE', 'PIEZAS X TIRA', 'TIRAS A CORTAR']]
            for c in self.componentes:
                comp_data.append([c['material'].get(), c['dimensiones'].get(),
                                   c['piezas_tira'].get(), c['tiras'].get()])
            t = Table(comp_data, colWidths=[2.5*inch, 2*inch, 1.25*inch, 1.25*inch])
            t.setStyle(TableStyle([
                ('GRID',       (0,0), (-1,-1), 1, colors.black),
                ('BACKGROUND', (0,0), (-1,0),  colors.HexColor(AZUL_MARINO)),
                ('TEXTCOLOR',  (0,0), (-1,0),  colors.white),
                ('FONTNAME',   (0,0), (-1,0),  'Helvetica-Bold'),
                ('FONTSIZE',   (0,0), (-1,-1), 9),
                ('ALIGN',      (0,0), (-1,-1), 'CENTER'),
            ]))
            story.append(t)
            story.append(Spacer(1, 0.15*inch))

        obs = self.txt_obs.get("1.0", "end-1c").strip()
        if obs:
            story.append(Paragraph(f"<b>OBSERVACIONES:</b> {obs}", styles['Normal']))
            story.append(Spacer(1, 0.1*inch))

        story.append(Paragraph(f"<b>ELABORÓ:</b> {self.ent_elaboro_nombre.get()}", styles['Normal']))
        story.append(Paragraph(f"<b>CARGO:</b> {self.ent_elaboro_cargo.get()}", styles['Normal']))
        story.append(Spacer(1, 0.1*inch))
        story.append(Paragraph(
            "<b>REVISIÓN 06</b> | EMITE: INGENIERÍA | REVISA: COORDINADORA CALIDAD | APRUEBA: DIRECTOR GENERAL",
            styles['Normal']))
        story.append(Paragraph(f"Fecha: {self.lbl_fecha_revision.cget('text')}", styles['Normal']))

        doc.build(story)
        messagebox.showinfo("PDF Generado", f"✓ Generado:\n{filename}")
        self.abrir_archivo(filename)

    # ══════════════════════════════════════════════════════════
    #  UTILIDADES
    # ══════════════════════════════════════════════════════════
    def abrir_archivo(self, path):
        if platform.system() == 'Windows':  os.startfile(path)
        elif platform.system() == 'Darwin': os.system(f'open "{path}"')
        else:                               os.system(f'xdg-open "{path}"')

    def guardar_json(self, ruta, data):
        try:
            with open(ruta, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar: {e}")

    def cargar_json(self, ruta):
        try:
            p = Path(ruta)
            if p.exists():
                with open(p, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except: pass
        return []

    def abrir_liberacion(self):
        for archivo in [
            "Programa\\liberacion_texto_grande.py",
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
                    messagebox.showerror("Error", f"No se pudo abrir: {e}")
                    return
        messagebox.showerror("Error",
                             "No se encontró el sistema de liberaciones.\n\n"
                             "Archivos buscados:\n"
                             "- Programa\\liberacion_texto_grande.py\n"
                             "- sistema_liberaciones_integrado_1.py\n"
                             "- sistema_liberaciones_integrado.py\n\n"
                             "Asegúrate de tener uno de estos archivos\n"
                             "en la misma carpeta.")


if __name__ == "__main__":
    app = AppAndamios()
    app.mainloop()