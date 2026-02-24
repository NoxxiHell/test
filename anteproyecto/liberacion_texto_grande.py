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
import os, platform, sys, subprocess

# Colores Corporativos
COLORS = {"azul": "#1a2b4c", "rojo": "#c83232", "blanco": "#ffffff", "gris": "#666666"}

class LiberacionApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.setup_window()
        self.init_data()
        self.build_ui()
    
    def setup_window(self):
        self.title("Sistema APT - Liberación 1")
        self.geometry("950x900")
        self.configure(fg_color=COLORS["blanco"])
        ctk.set_appearance_mode("light")
    
    def init_data(self):
        for folder in ["ordenes_apt", "liberaciones_apt", "pdfs_liberacion"]:
            Path(folder).mkdir(exist_ok=True)
        
        self.ordenes = self.load_json("ordenes_apt/ordenes.json")
        self.liberaciones = self.load_json("liberaciones_apt/liberaciones.json")
        self.folio = max([int(l.get('folio', 'APT-0').split('-')[1]) for l in self.liberaciones] or [0]) + 1
        self.materiales = []
    
    def build_ui(self):
        # Header
        self.header(["ANDAMIOS Y PROYECTOS TORRES S.A. DE C.V.", "CONTROL DE LIBERACIÓN 1"])
        
        main = ctk.CTkFrame(self, fg_color="transparent")
        main.pack(fill="both", expand=True, padx=30, pady=20)

        # --- SECCIÓN DE NAVEGACIÓN ---
        nav_frame = ctk.CTkFrame(main, fg_color="transparent")
        nav_frame.pack(fill="x", pady=(0, 15))
        
        ctk.CTkButton(nav_frame, text="⬅️ ORDEN DE FABRICACIÓN", fg_color=COLORS["gris"], 
                    font=("Arial", 12, "bold"), width=220, 
                    command=lambda: self.abrir_modulo("interfaz_corregida.py")).pack(side="left", padx=5)
        
        ctk.CTkButton(nav_frame, text="IR A LIBERACIÓN 2 ➡️", fg_color=COLORS["gris"], 
                    font=("Arial", 12, "bold"), width=220, 
                    command=lambda: self.abrir_modulo("liberacion 2.py")).pack(side="right", padx=5)
        
        # Separador visual
        ctk.CTkFrame(main, height=2, fg_color=COLORS["azul"]).pack(fill="x", pady=10)

        # Folio y Fecha
        top = ctk.CTkFrame(main, fg_color="transparent")
        top.pack(fill="x", pady=(0,15))
        self.lbl_folio = self.info_box(top, "FOLIO:", f"APT-{self.folio:04d}", "left", COLORS["rojo"])
        self.lbl_fecha = self.info_box(top, "FECHA:", datetime.now().strftime("%d/%m/%Y"), "right")
        
        # Selección de Orden
        self.combo_orden = self.labeled_combo(main, "Seleccionar Orden:", 
                                            [o["numero_orden"] for o in self.ordenes] or ["Sin órdenes"])
        ctk.CTkButton(main, text="CARGAR DATOS", fg_color=COLORS["azul"], 
                    command=self.cargar_orden, width=180).pack(pady=5, anchor="w")
        
        # Info Orden
        self.lbl_info = ctk.CTkLabel(self.bordered_frame(main, "INFORMACIÓN DE LA ORDEN"),
                                    text="Seleccione una orden", font=("Arial", 13, "bold"), 
                                    justify="left")
        self.lbl_info.pack(padx=20, pady=10)
        
        # Materiales
        ctk.CTkLabel(main, text="MATERIALES (PARTIDAS)", font=("Arial", 14, "bold"), 
                    text_color=COLORS["azul"]).pack(pady=5)
        self.frame_mat = ctk.CTkScrollableFrame(main, height=180, border_width=2, border_color=COLORS["azul"])
        self.frame_mat.pack(fill="both", expand=True, pady=5)
        ctk.CTkButton(main, text="+ Agregar Material", fg_color=COLORS["azul"], 
                    command=self.add_material, width=150).pack(pady=5, anchor="w")
        
        # Totales
        totales = ctk.CTkFrame(main, fg_color="transparent")
        totales.pack(fill="x", pady=10)
        self.ent_total = self.labeled_entry(totales, "TOTAL PZAS:", 100, "left")
        self.ent_muestreo = self.labeled_entry(totales, "PZAS MUESTREO:", 100, "left")
        ctk.CTkButton(totales, text="Calcular 13%", fg_color=COLORS["rojo"], 
                    command=self.calc_muestreo, width=120).pack(side="left", padx=10)
        
        # Observaciones
        ctk.CTkLabel(main, text="OBSERVACIONES:", font=("Arial", 12, "bold")).pack(anchor="w", pady=(10,0))
        self.txt_obs = ctk.CTkTextbox(main, height=70, border_width=1, border_color=COLORS["azul"])
        self.txt_obs.pack(fill="x", pady=5)
        
        # Factura y Liberado
        fact = ctk.CTkFrame(main, fg_color="transparent")
        fact.pack(fill="x", pady=5)
        self.ent_factura = self.labeled_entry(fact, "FACTURA N°:", 180, "left")
        self.check_lib = ctk.CTkCheckBox(fact, text="✓ LIBERADO", font=("Arial", 13, "bold"),
                                        fg_color=COLORS["rojo"])
        self.check_lib.pack(side="right", padx=20)
        
        # Botones de Acción
        btns = ctk.CTkFrame(main, fg_color="transparent")
        btns.pack(pady=15)
        for txt, cmd, col in [("GENERAR PDF", self.gen_pdf, COLORS["azul"]),
                            (" GUARDAR", self.save, COLORS["rojo"]),
                            (" LIMPIAR", self.clear, COLORS["gris"])]:
            ctk.CTkButton(btns, text=txt, fg_color=col, command=cmd, 
                        font=("Arial", 13, "bold"), width=200, height=38).pack(side="left", padx=8)

    # === LÓGICA DE NAVEGACIÓN MEJORADA ===
    def abrir_modulo(self, nombre_archivo):
        """Abre otro módulo y oculta el actual de forma segura"""
        ruta = Path(__file__).parent / nombre_archivo
        if ruta.exists():
            try:
                if platform.system() == 'Windows':
                    subprocess.Popen([sys.executable, str(ruta)], creationflags=subprocess.CREATE_NEW_CONSOLE)
                else:
                    subprocess.Popen([sys.executable, str(ruta)])
                self.after(500, self.withdraw) # Oculta la ventana en lugar de destruirla para evitar cierres
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo abrir: {e}")
        else:
            messagebox.showerror("Error", f"Archivo no encontrado: {nombre_archivo}")

    # === UI HELPERS ===
    def header(self, texts):
        h = ctk.CTkFrame(self, height=70, fg_color=COLORS["azul"], corner_radius=0)
        h.pack(fill="x", side="top")
        for i, txt in enumerate(texts):
            ctk.CTkLabel(h, text=txt, font=("Arial", 20 if i==0 else 14, "bold"), 
                        text_color=COLORS["blanco"]).pack(pady=8 if i==0 else 2)
    
    def info_box(self, parent, label, value, side, color="#000000"):
        frame = self.bordered_frame(parent, "")
        frame.pack(side=side, padx=5)
        ctk.CTkLabel(frame, text=label, font=("Arial", 12, "bold")).pack(side="left", padx=8, pady=8)
        lbl = ctk.CTkLabel(frame, text=value, font=("Arial", 16, "bold"), text_color=color)
        lbl.pack(side="left", padx=8, pady=8)
        return lbl
    
    def bordered_frame(self, parent, title):
        frame = ctk.CTkFrame(parent, fg_color=COLORS["blanco"], border_width=2, border_color=COLORS["azul"])
        frame.pack(fill="x", pady=8)
        if title:
            ctk.CTkLabel(frame, text=title, font=("Arial", 13, "bold"), 
                        text_color=COLORS["azul"]).pack(pady=8)
        return frame
    
    def labeled_combo(self, parent, label, values):
        ctk.CTkLabel(parent, text=label, font=("Arial", 13, "bold"), 
                    text_color=COLORS["azul"]).pack(anchor="w", pady=(8,0))
        combo = ctk.CTkComboBox(parent, values=values, width=380, height=32,
                            border_color=COLORS["azul"], button_color=COLORS["azul"])
        combo.pack(pady=5, anchor="w")
        if values: combo.set(values[0])
        return combo
    
    def labeled_entry(self, parent, label, width, side):
        ctk.CTkLabel(parent, text=label, font=("Arial", 11, "bold")).pack(side=side, padx=5)
        entry = ctk.CTkEntry(parent, width=width, border_color=COLORS["azul"])
        entry.pack(side=side, padx=5)
        return entry

    # === FUNCIONALIDAD ===
    def add_material(self):
        frame = ctk.CTkFrame(self.frame_mat, fg_color=COLORS["blanco"], border_width=1, border_color="#ccc")
        frame.pack(fill="x", pady=2, padx=5)
        ctk.CTkLabel(frame, text=f"{len(self.materiales)+1}.", width=25, 
                    font=("Arial", 11, "bold")).pack(side="left", padx=5)
        mat = ctk.CTkEntry(frame, placeholder_text="Material", width=380, border_color=COLORS["azul"])
        mat.pack(side="left", padx=5, pady=5)
        ctk.CTkLabel(frame, text="Cant:", font=("Arial", 10)).pack(side="left", padx=3)
        cant = ctk.CTkEntry(frame, width=70, border_color=COLORS["azul"])
        cant.pack(side="left", padx=3)
        ctk.CTkButton(frame, text="✕", width=28, fg_color=COLORS["rojo"], 
                    command=lambda: self.del_material(frame)).pack(side="right", padx=5)
        self.materiales.append({'frame': frame, 'mat': mat, 'cant': cant})
    
    def del_material(self, frame):
        for i, m in enumerate(self.materiales):
            if m['frame'] == frame:
                m['frame'].destroy()
                self.materiales.pop(i)
                break
        self.renumerar()
    
    def renumerar(self):
        for i, m in enumerate(self.materiales, 1):
            for w in m['frame'].winfo_children():
                if isinstance(w, ctk.CTkLabel) and w.cget("width") == 25:
                    w.configure(text=f"{i}.")
                    break
    
    def calc_muestreo(self):
        try:
            total = int(self.ent_total.get())
            self.ent_muestreo.delete(0, "end")
            self.ent_muestreo.insert(0, str(int(total * 0.13)))
        except: messagebox.showerror("Error", "Total inválido")
    
    def cargar_orden(self):
        num = self.combo_orden.get()
        if num == "Sin órdenes": return
        for o in self.ordenes:
            if o['numero_orden'] == num:
                info = f"Orden: {o['numero_orden']} | {o['tipo']}\n"
                info += f"Material: {o['material']} (Clave: {o['clave']})\n"
                info += f"Piezas: {o['piezas_total']} | Tubo: {o.get('material_tubo','N/A')}\n"
                info += f"Fecha: {o['fecha_creacion']}"
                self.lbl_info.configure(text=info)
                self.ent_total.delete(0, "end")
                self.ent_total.insert(0, str(o['piezas_total']))
                if not self.materiales:
                    self.add_material()
                    self.materiales[0]['mat'].insert(0, o['material'])
                    self.materiales[0]['cant'].insert(0, str(o['piezas_total']))
                return
    
    def save(self):
        if not self.validate(): return
        lib = {
            'folio': self.lbl_folio.cget("text"),
            'fecha': self.lbl_fecha.cget("text"),
            'orden': self.combo_orden.get(),
            'materiales': [{'nombre': m['mat'].get(), 'cantidad': m['cant'].get()} for m in self.materiales],
            'total_pzas': self.ent_total.get(),
            'pzas_muestreo': self.ent_muestreo.get(),
            'observaciones': self.txt_obs.get("1.0", "end-1c"),
            'factura': self.ent_factura.get(),
            'liberado': self.check_lib.get() == 1,
            'timestamp': datetime.now().isoformat()
        }
        self.liberaciones.append(lib)
        self.save_json("liberaciones_apt/liberaciones.json", self.liberaciones)
        messagebox.showinfo("Éxito", f"Liberación {lib['folio']} guardada")
        self.folio += 1
        self.lbl_folio.configure(text=f"APT-{self.folio:04d}")
    
    def gen_pdf(self):
        if not self.validate(): return
        filename = f"pdfs_liberacion/Lib_{self.lbl_folio.cget('text')}_{datetime.now():%Y%m%d_%H%M%S}.pdf"
        doc = SimpleDocTemplate(filename, pagesize=letter, topMargin=0.5*inch, bottomMargin=0.5*inch)
        story = []
        styles = getSampleStyleSheet()
        story.append(Paragraph("<b>ANDAMIOS Y PROYECTOS TORRES S.A. DE C.V.</b>", styles['Title']))
        story.append(Paragraph("CONTROL DE LIBERACIÓN 1", styles['Heading2']))
        story.append(Spacer(1, 0.2*inch))
        data = [['FOLIO:', self.lbl_folio.cget("text"), 'FECHA:', self.lbl_fecha.cget("text")]]
        story.append(self.pdf_table(data, [1*inch, 2*inch, 1*inch, 2*inch], True))
        story.append(Spacer(1, 0.15*inch))
        story.append(Paragraph("<b>INFORMACIÓN:</b>", styles['Heading3']))
        for line in self.lbl_info.cget("text").split('\n'):
            if line.strip(): story.append(Paragraph(line, styles['Normal']))
        story.append(Spacer(1, 0.15*inch))
        story.append(Paragraph("<b>MATERIALES:</b>", styles['Heading3']))
        mat_data = [['#', 'MATERIAL', 'CANTIDAD']]
        mat_data += [[str(i+1), m['mat'].get(), m['cant'].get()] for i, m in enumerate(self.materiales)]
        story.append(self.pdf_table(mat_data, [0.5*inch, 4*inch, 1.5*inch], True))
        story.append(Spacer(1, 0.15*inch))
        data = [['TOTAL PZAS:', self.ent_total.get(), 'MUESTREO:', self.ent_muestreo.get()]]
        story.append(self.pdf_table(data, [1.5*inch]*4, True))
        story.append(Spacer(1, 0.15*inch))
        if obs := self.txt_obs.get("1.0", "end-1c").strip():
            story.append(Paragraph(f"<b>OBS:</b> {obs}", styles['Normal']))
            story.append(Spacer(1, 0.1*inch))
        data = [['FACTURA:', self.ent_factura.get(), 'LIBERADO:', '✓ SÍ' if self.check_lib.get() else '✗ NO']]
        story.append(self.pdf_table(data, [1.5*inch, 2*inch, 1.5*inch, 1.5*inch], True))
        doc.build(story)
        messagebox.showinfo("PDF Generado", f"Guardado en:\n{filename}")
        self.open_file(filename)
    
    def pdf_table(self, data, widths, header=False):
        t = Table(data, colWidths=widths)
        style = [('GRID', (0,0), (-1,-1), 1, colors.black), ('ALIGN', (0,0), (-1,-1), 'CENTER'),
                ('FONTNAME', (0,0), (-1,-1), 'Helvetica-Bold'), ('FONTSIZE', (0,0), (-1,-1), 10)]
        if header:
            style += [('BACKGROUND', (0,0), (-1,0), colors.HexColor(COLORS["azul"])),
                    ('TEXTCOLOR', (0,0), (-1,0), colors.white)]
        t.setStyle(TableStyle(style))
        return t
    
    def clear(self):
        self.lbl_info.configure(text="Seleccione una orden")
        for entry in [self.ent_total, self.ent_muestreo, self.ent_factura]:
            entry.delete(0, "end")
        self.txt_obs.delete("1.0", "end")
        self.check_lib.deselect()
        for m in self.materiales[:]:
            m['frame'].destroy()
        self.materiales.clear()
        self.lbl_fecha.configure(text=datetime.now().strftime("%d/%m/%Y"))

    def validate(self):
        if not self.ent_total.get():
            messagebox.showerror("Error", "Ingrese total de piezas")
            return False
        if not self.materiales:
            messagebox.showerror("Error", "Agregue al menos un material")
            return False
        return True
    
    def load_json(self, path):
        try:
            if Path(path).exists():
                with open(path, 'r', encoding='utf-8') as f: return json.load(f)
        except: pass
        return []
    
    def save_json(self, path, data):
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def open_file(self, path):
        if platform.system() == 'Windows': os.startfile(path)
        elif platform.system() == 'Darwin': os.system(f'open "{path}"')
        else: os.system(f'xdg-open "{path}"')

if __name__ == "__main__":
    LiberacionApp().mainloop()