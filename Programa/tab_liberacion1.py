# tab_liberacion.py
import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER
from config import AZUL_MARINO, ROJO_APT, BLANCO, guardar_json, abrir_archivo

class TabLiberacion(ctk.CTkFrame):
    def __init__(self, parent, app_principal, lib1_data):
        super().__init__(parent, fg_color="transparent")
        
        self.app_principal = app_principal
        self.lib1_data = lib1_data
        self.partidas_lib1 = []
        
        self.setup_ui()

    def setup_ui(self):
        # Título
        titulo_frame = ctk.CTkFrame(self, fg_color=AZUL_MARINO, corner_radius=8)
        titulo_frame.pack(fill="x", padx=10, pady=(10, 5))
        ctk.CTkLabel(titulo_frame, text="CONTROL DE LIBERACIÓN 1  •  FIG01-00",
                     font=("Arial", 16, "bold"), text_color=BLANCO).pack(side="left", padx=15, pady=8)
        ctk.CTkLabel(titulo_frame, text="SISTEMA DE GESTIÓN DE CALIDAD ISO 9001:2015",
                     font=("Arial", 10), text_color="#aabbcc").pack(side="right", padx=15)

        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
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
        self.lib1_revisor_nombre = self.crear_campo(firma_inner, "Nombre:", "Ing. Alvarez Cerecedo Johan Jafet", 350)
        self.lib1_revisor_cargo  = self.crear_campo(firma_inner, "Cargo:", "Inspector de Calidad", 250)

        # ── Footer revisión ───────────────────────────────────
        footer = ctk.CTkFrame(scroll, fg_color=AZUL_MARINO, corner_radius=6)
        footer.pack(fill="x", pady=(5, 10))
        ctk.CTkLabel(footer,
                     text="REVISIÓN 00  |  EMITE: INSPECTOR DE CALIDAD  |  "
                          "REVISA: COORDINADORA DE GESTIÓN DE CALIDAD  |  APRUEBA: DIRECTOR GENERAL",
                     font=("Arial", 9), text_color="#aabbcc").pack(pady=6)

        # ── Botones principales lib1 ───────────────────────────
        self.lib1_btns_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.lib1_btns_frame.pack(pady=12)
        ctk.CTkButton(self.lib1_btns_frame, text="📄 GENERAR PDF LIB-1",
                      fg_color=AZUL_MARINO, hover_color=ROJO_APT,
                      font=("Arial", 13, "bold"), command=self.generar_pdf_lib1,
                      width=230, height=42).pack(side="left", padx=8)
        ctk.CTkButton(self.lib1_btns_frame, text="💾 GUARDAR LIB-1",
                      fg_color=ROJO_APT, hover_color=AZUL_MARINO,
                      font=("Arial", 13, "bold"), command=self.guardar_lib1,
                      width=200, height=42).pack(side="left", padx=8)
        
        ctk.CTkButton(self.lib1_btns_frame, text="➡️ IR A ORDENES DE FABRICACIÓN",
                      fg_color="#666666", hover_color=AZUL_MARINO,
                      font=("Arial", 13, "bold"), 
                      command=lambda: self.app_principal.tabview.set("Orden de Fabricación"),
                      width=230, height=42).pack(side="left", padx=8)

        self.lib1_scroll = scroll

    def crear_campo(self, parent, texto, placeholder, width=None):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(pady=4, fill="x", side="left", padx=5)
        ctk.CTkLabel(frame, text=texto, font=("Arial", 11, "bold")).pack(anchor="w")
        entry = ctk.CTkEntry(frame, placeholder_text=placeholder, border_color=AZUL_MARINO,
                             width=width if width else 200)
        entry.pack(fill="x")
        return entry

    def agregar_partida_lib1(self, material="", total="", muestreo="", obs="", factura="", liberado=False):
        num = len(self.partidas_lib1) + 1
        row = ctk.CTkFrame(self.lib1_partidas_frame, fg_color=BLANCO,
                           border_width=1, border_color="#dddddd", height=40)
        row.pack(fill="x", pady=2, padx=3)
        row.pack_propagate(False)

        ctk.CTkLabel(row, text=str(num), font=("Arial", 10, "bold"),
                     text_color=AZUL_MARINO).place(relx=0, rely=0.1, relwidth=0.05, relheight=0.8)

        ent_mat = ctk.CTkEntry(row, font=("Arial", 10), border_color=AZUL_MARINO, placeholder_text="Material")
        ent_mat.place(relx=0.05, rely=0.1, relwidth=0.29, relheight=0.8)
        if material: ent_mat.insert(0, material)

        ent_tot = ctk.CTkEntry(row, font=("Arial", 10), border_color=AZUL_MARINO, placeholder_text="0")
        ent_tot.place(relx=0.35, rely=0.1, relwidth=0.09, relheight=0.8)
        if total: ent_tot.insert(0, total)

        ent_mue = ctk.CTkEntry(row, font=("Arial", 10), border_color=AZUL_MARINO, placeholder_text="0")
        ent_mue.place(relx=0.45, rely=0.1, relwidth=0.11, relheight=0.8)
        if muestreo: ent_mue.insert(0, muestreo)

        ent_obs = ctk.CTkEntry(row, font=("Arial", 10), border_color=AZUL_MARINO, placeholder_text="Observaciones")
        ent_obs.place(relx=0.57, rely=0.1, relwidth=0.25, relheight=0.8)
        if obs: ent_obs.insert(0, obs)

        ent_fac = ctk.CTkEntry(row, font=("Arial", 10), border_color=AZUL_MARINO, placeholder_text="Factura")
        ent_fac.place(relx=0.83, rely=0.1, relwidth=0.09, relheight=0.8)
        if factura: ent_fac.insert(0, factura)

        var_lib = ctk.BooleanVar(value=liberado)
        ctk.CTkCheckBox(row, text="", variable=var_lib, width=20,
                        fg_color=ROJO_APT, border_color=AZUL_MARINO
                        ).place(relx=0.93, rely=0.15, relwidth=0.04, relheight=0.7)

        ctk.CTkButton(row, text="✕", width=22, height=22, fg_color=ROJO_APT, hover_color="#a02020",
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
            "folio":            folio,
            "nivel_inspeccion": self.lib1_nivel.get(),
            "fecha":            self.lib1_fecha.cget("text"),
            "revisor_nombre":   self.lib1_revisor_nombre.get().strip(),
            "revisor_cargo":    self.lib1_revisor_cargo.get().strip(),
            "partidas": [{
                'material': p['material'].get(), 'total':    p['total'].get(),
                'muestreo': p['muestreo'].get(), 'obs':      p['obs'].get(),
                'factura':  p['factura'].get(),  'liberado': p['liberado'].get()
            } for p in self.partidas_lib1],
            "fecha_creacion": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        self.lib1_data.append(registro)
        guardar_json("liberaciones_apt/liberaciones1.json", self.lib1_data)
        self.mostrar_lib1_guardada(registro)

    def mostrar_lib1_guardada(self, reg):
        self.lib1_scroll.destroy()
        self.lib1_btns_frame.destroy()

        ro = ctk.CTkScrollableFrame(self, fg_color="transparent")
        ro.pack(fill="both", expand=True, padx=15, pady=5)

        def lbl_val(parent, titulo, valor, row, col_t=0, col_v=1, span=False):
            ctk.CTkLabel(parent, text=titulo, font=("Arial", 11, "bold"),
                         text_color=AZUL_MARINO).grid(row=row, column=col_t,
                         sticky="w", padx=(10, 5), pady=4)
            ctk.CTkLabel(parent, text=valor, font=("Arial", 11),
                         text_color="#222222").grid(row=row, column=col_v,
                         sticky="w", padx=5, pady=4,
                         columnspan=3 if span else 1)

        info = ctk.CTkFrame(ro, fg_color="#f0f4fa", border_width=1,
                             border_color=AZUL_MARINO, corner_radius=8)
        info.pack(fill="x", pady=(10, 6), padx=5)
        lbl_val(info, "Folio:",             reg['folio'],             0)
        lbl_val(info, "Fecha:",             reg['fecha'],             0, 2, 3)
        lbl_val(info, "Nivel Inspección:",  reg['nivel_inspeccion'],  1)
        lbl_val(info, "Revisor:",           reg['revisor_nombre'],    2)
        lbl_val(info, "Cargo:",             reg['revisor_cargo'],     2, 2, 3)

        ctk.CTkLabel(ro, text="PARTIDAS REGISTRADAS",
                     font=("Arial", 13, "bold"), text_color=AZUL_MARINO
                     ).pack(pady=(14, 5), anchor="w", padx=5)

        hdr = ctk.CTkFrame(ro, fg_color=AZUL_MARINO, height=36, corner_radius=6)
        hdr.pack(fill="x", padx=5)
        hdr.pack_propagate(False)
        cols_hdr = [("#",0.05),("MATERIAL",0.30),("TOTAL PZAS",0.10),
                    ("PZAS MUESTREO",0.12),("OBSERVACIONES",0.26),
                    ("FACTURA N°",0.10),("LIBERADO",0.07)]
        x = 0
        for t, w in cols_hdr:
            ctk.CTkLabel(hdr, text=t, font=("Arial", 9, "bold"),
                         text_color=BLANCO).place(relx=x, rely=0, relwidth=w, relheight=1)
            x += w

        for i, p in enumerate(reg['partidas']):
            bg = BLANCO if i % 2 == 0 else "#f5f7fa"
            fila = ctk.CTkFrame(ro, fg_color=bg, height=36,
                                border_width=1, border_color="#dddddd")
            fila.pack(fill="x", padx=5, pady=1)
            fila.pack_propagate(False)

            liberado_txt = "✓" if p['liberado'] else "—"
            valores = [str(i+1), p['material'], p['total'], p['muestreo'],
                       p['obs'], p['factura'], liberado_txt]
            anchos  = [0.05, 0.30, 0.10, 0.12, 0.26, 0.10, 0.07]
            x = 0
            for val, w in zip(valores, anchos):
                ctk.CTkLabel(fila, text=val, font=("Arial", 10),
                             text_color="#222222").place(relx=x+0.005, rely=0.1,
                             relwidth=w-0.01, relheight=0.8)
                x += w

        footer = ctk.CTkFrame(ro, fg_color=AZUL_MARINO, corner_radius=6)
        footer.pack(fill="x", pady=(16, 6), padx=5)
        ctk.CTkLabel(footer, text="REVISIÓN 00  |  EMITE: INSPECTOR DE CALIDAD  |  REVISA: COORDINADORA DE GESTIÓN DE CALIDAD  |  APRUEBA: DIRECTOR GENERAL",
                     font=("Arial", 9), text_color="#aabbcc").pack(pady=6)

        nav = ctk.CTkFrame(self, fg_color="transparent")
        nav.pack(pady=18)
        ctk.CTkLabel(nav, text=f"✅  Liberación 1 guardada  —  Folio {reg['folio']}",
                     font=("Arial", 13, "bold"), text_color="#2a7a2a").pack(pady=(0, 10))
        ctk.CTkButton(nav, text="➡️  IR A ORDEN DE FABRICACIÓN", fg_color=AZUL_MARINO, hover_color=ROJO_APT, font=("Arial", 15, "bold"),
                      command=lambda: self.app_principal.tabview.set("Orden de Fabricación"),
                      width=380, height=52).pack()

    def generar_pdf_lib1(self):
        folio = self.lib1_folio.get().strip()
        if not folio:
            messagebox.showerror("Error", "El folio es obligatorio"); return

        filename = f"pdfs_ordenes/Lib1_{folio}_{datetime.now():%Y%m%d_%H%M%S}.pdf"
        doc = SimpleDocTemplate(filename, pagesize=letter, topMargin=0.5*inch, bottomMargin=0.5*inch, leftMargin=0.5*inch, rightMargin=0.5*inch)
        story  = []
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle('T', parent=styles['Title'], fontSize=13, textColor=colors.HexColor(AZUL_MARINO), alignment=TA_CENTER)
        sub_style   = ParagraphStyle('S', parent=styles['Normal'], fontSize=9, textColor=colors.HexColor(AZUL_MARINO), alignment=TA_CENTER)
        bold_style  = ParagraphStyle('B', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=10)

        hdr_data = [[
            Paragraph("<b>ANDAMIOS Y PROYECTOS TORRES S.A. DE C.V.</b>", title_style),
            Paragraph("SISTEMA DE GESTIÓN DE CALIDAD ISO 9001:2015<br/><b>CONTROL DE LIBERACIÓN 1</b>", sub_style),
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
            Paragraph(f"Nivel General de Inspección:<br/>Reducido [{'X' if nivel=='Reducido' else ' '}]  &nbsp;Normal [{'X' if nivel=='Normal' else ' '}]  &nbsp;Riguroso [{'X' if nivel=='Riguroso' else ' '}]<br/><i>Nivel de Calidad Aceptable (NCA): 4.0%</i>", styles['Normal']),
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

        tbl_data = [['PARTIDA', 'MATERIALES', 'TOTAL\nPZAS', 'PZAS\nMUESTREO', 'OBSERVACIONES', 'FACTURA\nN°', 'LIBERADO']]
        for i, p in enumerate(self.partidas_lib1, 1):
            tbl_data.append([str(i), p['material'].get(), p['total'].get(), p['muestreo'].get(), p['obs'].get(), p['factura'].get(), "✓" if p['liberado'].get() else ""])
        while len(tbl_data) < 9:
            tbl_data.append(['', '', '', '', '', '', ''])

        t_part = Table(tbl_data, colWidths=[0.55*inch, 2.2*inch, 0.65*inch, 0.75*inch, 2.2*inch, 0.75*inch, 0.6*inch])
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

        firma_style = ParagraphStyle('F', parent=styles['Normal'], alignment=TA_CENTER, fontSize=10)
        story.append(Paragraph(f"<b>{self.lib1_revisor_nombre.get()}</b><br/>{self.lib1_revisor_cargo.get()}", firma_style))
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
        abrir_archivo(filename)