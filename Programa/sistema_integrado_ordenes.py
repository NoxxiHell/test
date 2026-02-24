# ============================================================================
# SISTEMA INTEGRADO - ANDAMIOS TORRES
# Login + Roles + Órdenes de Fabricación
# ============================================================================

import customtkinter as ctk
from tkinter import messagebox, ttk
import mysql.connector
import hashlib
from datetime import datetime
from pathlib import Path
import json
import openpyxl
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER
import os
import platform

# --- CONFIGURACIÓN DE COLORES CORPORATIVOS ---
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

COLOR_AZUL_MARINO = "#1a2b4a"
COLOR_ROJO = "#d32f2f"
COLOR_GRIS_CLARO = "#e0e0e0"
COLOR_BLANCO = "#ffffff"
COLOR_AZUL_ACENTO = "#2c3e50"
COLOR_VERDE = "#2e7d32"

# --- SISTEMA DE ROLES Y NIVELES ---
ROLES_NIVEL = {
    'Subdirector_General': 1,
    'Ingeniero': 1,
    'Jefe_Produccion': 2,
    'Encargado_CC_Corte': 3,
    'Encargado_CC_Pintura': 3,
    'Encargado_CC_Soldadura': 3,
    'Soldador': 4,
    'Pintor': 4,
    'Cortador': 4,
    'Ayudante': 4
}

OPERARIOS = ['Soldador', 'Pintor', 'Cortador', 'Ayudante']


# ============================================================================
# CARGAR BASE DE DATOS DESDE EL EXCEL
# ============================================================================
def cargar_base_datos():
    """Lee la hoja 'basededatos' del Excel y devuelve un dict indexado por descripción"""
    rutas_excel = [
        "FIG03-05 Orden de Fabricación.xlsx",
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
        self.title("Andamios Torres - Sistema de Producción")
        self.geometry("500x700")
        self.configure(fg_color=COLOR_AZUL_MARINO)
        self.resizable(False, False)
        self.usuario_actual = None
        
        # Para el módulo de órdenes
        self.componentes = []
        self.ordenes = []
        self.base_datos = {}
        self.lista_productos = []
        
        # Crear carpetas necesarias
        for folder in ["ordenes_apt", "pdfs_ordenes"]:
            Path(folder).mkdir(exist_ok=True)
        
        self.mostrar_login()

    def obtener_conexion(self):
        try:
            return mysql.connector.connect(
                host='127.0.0.1', port=3306, user='root', 
                password='', database='andamios_torres'
            )
        except Exception as e:
            messagebox.showerror("Error de Conexión", f"No se pudo conectar a la BD: {e}")
            return None

    def registrar_auditoria(self, accion, detalles=""):
        """Registra acciones en la tabla de auditoría"""
        if not self.usuario_actual:
            return
        conn = self.obtener_conexion()
        if conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO auditoria (id_empleado, accion, detalles) VALUES (%s, %s, %s)",
                (self.usuario_actual['id_empleado'], accion, detalles)
            )
            conn.commit()
            conn.close()

    # ==================== LOGIN ====================
    def mostrar_login(self):
        self.limpiar_ventana()
        self.geometry("500x700")
        
        frame_login = ctk.CTkFrame(self, fg_color=COLOR_AZUL_ACENTO, corner_radius=20)
        frame_login.pack(pady=40, padx=40, fill="both", expand=True)
        
        header_frame = ctk.CTkFrame(frame_login, fg_color="transparent")
        header_frame.pack(pady=(30, 10))
        
        ctk.CTkLabel(header_frame, text="⚙", font=("Arial", 60), 
                     text_color=COLOR_GRIS_CLARO).pack()
        ctk.CTkLabel(header_frame, text="ANDAMIOS", font=("Roboto", 32, "bold"),
                     text_color=COLOR_BLANCO).pack()
        ctk.CTkLabel(header_frame, text="TORRES", font=("Roboto", 32, "bold"),
                     text_color=COLOR_ROJO).pack()
        ctk.CTkLabel(header_frame, text="Sistema de Producción", 
                     font=("Roboto", 12), text_color=COLOR_GRIS_CLARO).pack(pady=(5,0))
        
        separador = ctk.CTkFrame(frame_login, height=2, fg_color=COLOR_ROJO)
        separador.pack(fill="x", padx=50, pady=20)
        
        ctk.CTkLabel(frame_login, text="INICIAR SESIÓN", 
                     font=("Roboto", 18, "bold"), 
                     text_color=COLOR_BLANCO).pack(pady=(10, 20))
        
        self.ent_id = ctk.CTkEntry(
            frame_login, placeholder_text="📋 ID de Empleado", 
            width=320, height=45, font=("Roboto", 14),
            fg_color=COLOR_AZUL_MARINO, border_color=COLOR_ROJO, border_width=2
        )
        self.ent_id.pack(pady=10)
        
        self.ent_pass = ctk.CTkEntry(
            frame_login, placeholder_text="🔒 Contraseña", show="●",
            width=320, height=45, font=("Roboto", 14),
            fg_color=COLOR_AZUL_MARINO, border_color=COLOR_ROJO, border_width=2
        )
        self.ent_pass.pack(pady=10)
        
        ctk.CTkButton(
            frame_login, text="ENTRAR", command=self.ejecutar_login,
            width=320, height=45, font=("Roboto", 16, "bold"),
            fg_color=COLOR_ROJO, hover_color="#b71c1c", corner_radius=10
        ).pack(pady=20)
        
        ctk.CTkLabel(frame_login, text="© 2025 Andamios Torres S.A. de C.V.", 
                     font=("Roboto", 10), 
                     text_color=COLOR_GRIS_CLARO).pack(side="bottom", pady=20)

    def ejecutar_login(self):
        conn = self.obtener_conexion()
        if not conn: return
        
        cursor = conn.cursor(dictionary=True)
        id_user = self.ent_id.get().strip()
        pw_hash = hashlib.sha256(self.ent_pass.get().encode()).hexdigest()

        cursor.execute("SELECT * FROM usuarios WHERE id_empleado = %s", (id_user,))
        user = cursor.fetchone()

        if user:
            if user['estatus'] == 'Bloqueado':
                messagebox.showerror("🔒 Cuenta Bloqueada", 
                    "Tu cuenta ha sido bloqueada.\n\nContacta al Subdirector General.")
            elif user['password_hash'] == pw_hash:
                cursor.execute("UPDATE usuarios SET intentos_fallidos = 0, ultimo_acceso = NOW() WHERE id_empleado = %s", (id_user,))
                conn.commit()
                self.usuario_actual = user
                self.registrar_auditoria("Inicio de sesión exitoso")
                conn.close()
                
                # Cargar datos necesarios
                self.cargar_datos_iniciales()
                
                self.mostrar_menu_principal()
            else:
                intentos = user['intentos_fallidos'] + 1
                cursor.execute("UPDATE usuarios SET intentos_fallidos = %s WHERE id_empleado = %s", 
                              (intentos, id_user))
                if intentos >= 3:
                    cursor.execute("UPDATE usuarios SET estatus = 'Bloqueado' WHERE id_empleado = %s", 
                                  (id_user,))
                    messagebox.showwarning("⚠ Alerta de Seguridad", 
                        "3 intentos fallidos detectados.\n\n❌ Cuenta bloqueada")
                else:
                    messagebox.showerror("✗ Contraseña Incorrecta", 
                        f"Credenciales inválidas.\n\nIntento {intentos} de 3")
                conn.commit()
        else:
            messagebox.showerror("✗ Usuario No Encontrado", 
                "El ID de empleado no está registrado.")
        conn.close()

    def cargar_datos_iniciales(self):
        """Carga datos necesarios al iniciar sesión"""
        self.base_datos = cargar_base_datos()
        self.lista_productos = sorted(self.base_datos.keys())
        self.ordenes = self.cargar_ordenes()

    # ==================== MENÚ PRINCIPAL ====================
    def mostrar_menu_principal(self):
        self.limpiar_ventana()
        self.geometry("800x600")
        
        # Header
        header = ctk.CTkFrame(self, fg_color=COLOR_AZUL_ACENTO, height=100)
        header.pack(fill="x", padx=20, pady=(20, 10))
        
        ctk.CTkLabel(header, text=f"👤 {self.usuario_actual['nombre']}", 
                     font=("Roboto", 18, "bold"), 
                     text_color=COLOR_BLANCO).pack(pady=5)
        ctk.CTkLabel(header, text=f"{self.usuario_actual['puesto']} - {self.usuario_actual['rango'].replace('_', ' ')}", 
                     font=("Roboto", 12), 
                     text_color=COLOR_GRIS_CLARO).pack()
        
        ctk.CTkButton(header, text="🚪 Cerrar Sesión", 
                     command=self.cerrar_sesion,
                     width=120, height=30, fg_color=COLOR_ROJO,
                     font=("Roboto", 11)).pack(pady=5)
        
        # Menú según rol
        menu_frame = ctk.CTkFrame(self, fg_color="transparent")
        menu_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        nivel = self.usuario_actual['nivel_acceso']
        rango = self.usuario_actual['rango']
        
        # NIVEL 1: Subdirector e Ingeniero
        if nivel == 1:
            self.crear_boton_menu(menu_frame, "📋 Órdenes de Fabricación", 
                                 self.modulo_ordenes_fabricacion, 0, 0)
            self.crear_boton_menu(menu_frame, "👥 Gestión de Usuarios", 
                                 self.mostrar_gestion_usuarios, 0, 1)
            self.crear_boton_menu(menu_frame, "📊 Dashboard Producción", 
                                 self.dashboard_produccion, 1, 0)
            self.crear_boton_menu(menu_frame, "✅ Control de Calidad", 
                                 self.modulo_calidad, 1, 1)
            self.crear_boton_menu(menu_frame, "📈 Reportes Generales", 
                                 self.modulo_reportes, 2, 0)
            self.crear_boton_menu(menu_frame, "🔍 Auditoría", 
                                 self.ver_auditoria, 2, 1)
        
        # NIVEL 2: Jefe de Producción (ACCESO A ÓRDENES)
        elif nivel == 2:
            self.crear_boton_menu(menu_frame, "📋 Órdenes de Fabricación", 
                                 self.modulo_ordenes_fabricacion, 0, 0)
            self.crear_boton_menu(menu_frame, "👷 Gestión de Operarios", 
                                 self.gestion_operarios, 0, 1)
            self.crear_boton_menu(menu_frame, "📊 Dashboard Producción", 
                                 self.dashboard_produccion, 1, 0)
            self.crear_boton_menu(menu_frame, "📈 Reportes", 
                                 self.modulo_reportes, 1, 1)
        
        # NIVEL 3: Encargados de CC
        elif nivel == 3:
            area = rango.split('_')[-1]
            self.crear_boton_menu(menu_frame, f"✅ Control de Calidad - {area}", 
                                 lambda: self.modulo_cc_especifico(area), 0, 0)
            self.crear_boton_menu(menu_frame, f"📊 Dashboard {area}", 
                                 lambda: self.dashboard_area(area), 0, 1)
        
        # NIVEL 4: Operarios
        else:
            self.crear_boton_menu(menu_frame, "📝 Registrar Trabajo", 
                                 self.registrar_trabajo, 0, 0)
            self.crear_boton_menu(menu_frame, "📊 Mi Producción", 
                                 self.mi_produccion, 0, 1)

    def crear_boton_menu(self, parent, texto, comando, fila, columna):
        btn = ctk.CTkButton(
            parent, text=texto, command=comando,
            width=350, height=80, font=("Roboto", 16, "bold"),
            fg_color=COLOR_AZUL_ACENTO, hover_color=COLOR_ROJO,
            corner_radius=15
        )
        btn.grid(row=fila, column=columna, padx=10, pady=10, sticky="nsew")
        parent.grid_rowconfigure(fila, weight=1)
        parent.grid_columnconfigure(columna, weight=1)

    def cerrar_sesion(self):
        self.registrar_auditoria("Cerró sesión")
        self.usuario_actual = None
        self.mostrar_login()

    # ==================== MÓDULO DE ÓRDENES DE FABRICACIÓN ====================
    def modulo_ordenes_fabricacion(self):
        """Módulo completo de órdenes de fabricación"""
        self.limpiar_ventana()
        self.geometry("1100x900")
        
        # Header
        header = ctk.CTkFrame(self, height=80, fg_color=COLOR_AZUL_MARINO, corner_radius=0)
        header.pack(fill="x", side="top")
        
        info_frame = ctk.CTkFrame(header, fg_color="transparent")
        info_frame.pack(side="left", padx=20)
        ctk.CTkLabel(info_frame, text="ÓRDENES DE FABRICACIÓN", 
                    font=("Arial", 20, "bold"), text_color=COLOR_BLANCO).pack(anchor="w")
        ctk.CTkLabel(info_frame, text=f"Usuario: {self.usuario_actual['nombre']}", 
                    font=("Arial", 10), text_color=COLOR_GRIS_CLARO).pack(anchor="w")
        
        ctk.CTkButton(header, text="← Volver al Menú", 
                     command=self.mostrar_menu_principal,
                     fg_color=COLOR_ROJO, width=150).pack(side="right", padx=20, pady=20)
        
        # Contenido scrollable
        scroll = ctk.CTkScrollableFrame(self, fg_color=COLOR_BLANCO)
        scroll.pack(fill="both", expand=True, padx=20, pady=10)
        
        # === DATOS PRINCIPALES ===
        ctk.CTkLabel(scroll, text="DATOS DE LA ORDEN", 
                    font=("Arial", 16, "bold"), text_color=COLOR_AZUL_MARINO).pack(pady=15, anchor="w")
        
        top = ctk.CTkFrame(scroll, fg_color="transparent")
        top.pack(fill="x", pady=10)
        
        left = ctk.CTkFrame(top, fg_color="transparent")
        left.pack(side="left", fill="x", expand=True)
        self.combo_tipo = self.crear_combo(left, "Tipo de Orden:", ["ESTANDAR", "PRIORITARIO"])
        
        right = ctk.CTkFrame(top, fg_color="transparent")
        right.pack(side="right")
        self.ent_orden = self.crear_campo(right, "Orden N°:", "510", 150)
        
        f_frame = ctk.CTkFrame(right, fg_color="transparent")
        f_frame.pack(pady=4, side="left", padx=5)
        ctk.CTkLabel(f_frame, text="Fecha:", font=("Arial", 11, "bold")).pack(anchor="w")
        self.lbl_fecha = ctk.CTkLabel(f_frame, text=datetime.now().strftime("%d/%m/%Y"),
                                     font=("Arial", 11), fg_color="#f0f0f0", corner_radius=5,
                                     width=150, height=28, text_color="#000")
        self.lbl_fecha.pack()
        
        # === BUSCADOR DE PRODUCTO ===
        ctk.CTkLabel(scroll, text="BUSCAR PRODUCTO", 
                    font=("Arial", 14, "bold"), text_color=COLOR_AZUL_MARINO).pack(pady=(15,5), anchor="w")
        
        buscar_frame = ctk.CTkFrame(scroll, fg_color="#f8f8f8", border_width=2, border_color=COLOR_AZUL_MARINO)
        buscar_frame.pack(fill="x", pady=5)
        
        ctk.CTkLabel(buscar_frame, text="Seleccionar Producto:", 
                    font=("Arial", 11, "bold"), text_color="#000").pack(anchor="w", padx=10, pady=(8,0))
        
        self.combo_producto = ctk.CTkComboBox(
            buscar_frame,
            values=self.lista_productos if self.lista_productos else ["Sin base de datos"],
            width=700, height=32,
            border_color=COLOR_AZUL_MARINO,
            button_color=COLOR_AZUL_MARINO,
            font=("Arial", 11)
        )
        self.combo_producto.pack(padx=10, pady=8, fill="x")
        
        ctk.CTkButton(buscar_frame, text="⚡ CARGAR DATOS DEL PRODUCTO", 
                     fg_color=COLOR_ROJO, hover_color=COLOR_AZUL_MARINO,
                     font=("Arial", 12, "bold"),
                     command=self.cargar_producto, width=280, height=32).pack(padx=10, pady=(0,10))
        
        # === MATERIAL A FABRICAR ===
        ctk.CTkLabel(scroll, text="MATERIAL A FABRICAR", 
                    font=("Arial", 14, "bold"), text_color=COLOR_AZUL_MARINO).pack(pady=(15,5), anchor="w")
        
        self.ent_material = ctk.CTkEntry(scroll, placeholder_text="Nombre del producto",
                                        border_color=COLOR_AZUL_MARINO, height=35, font=("Arial", 12),
                                        fg_color=COLOR_BLANCO, text_color="#000")
        self.ent_material.pack(fill="x", pady=5)
        
        mat_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        mat_frame.pack(fill="x", pady=5)
        self.ent_clave = self.crear_campo(mat_frame, "Clave:", "179", 150)
        self.ent_piezas_total = self.crear_campo(mat_frame, "Piezas a Fabricar:", "300", 150)
        
        # === COMPONENTES ===
        ctk.CTkLabel(scroll, text="COMPONENTES", 
                    font=("Arial", 14, "bold"), text_color=COLOR_AZUL_MARINO).pack(pady=(20,10), anchor="w")
        
        hdr = ctk.CTkFrame(scroll, fg_color=COLOR_AZUL_MARINO, height=35)
        hdr.pack(fill="x", pady=(0,5))
        
        for i, (h, w) in enumerate(zip(
            ["MATERIAL", "DIMENSIONES", "PIEZAS X TIRA", "TIRAS A CORTAR"],
            [0.4, 0.25, 0.15, 0.20]
        )):
            ctk.CTkLabel(hdr, text=h, font=("Arial", 10, "bold"), text_color=COLOR_BLANCO).place(
                relx=sum([0.4, 0.25, 0.15, 0.20][:i]), rely=0, relwidth=w, relheight=1)
        
        self.componentes_frame = ctk.CTkScrollableFrame(scroll, height=200, 
                                                        border_width=2, border_color=COLOR_AZUL_MARINO,
                                                        fg_color=COLOR_BLANCO)
        self.componentes_frame.pack(fill="both", pady=5)
        
        btn_comp = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_comp.pack(fill="x", pady=5)
        ctk.CTkButton(btn_comp, text="+ Agregar Componente", 
                     fg_color=COLOR_AZUL_MARINO, hover_color=COLOR_ROJO,
                     command=self.agregar_componente, width=180).pack(side="left")
        ctk.CTkButton(btn_comp, text="🗑 Limpiar", 
                     fg_color="#888888",
                     command=self.limpiar_componentes, width=120).pack(side="left", padx=10)
        
        # === OBSERVACIONES ===
        ctk.CTkLabel(scroll, text="OBSERVACIONES:", 
                    font=("Arial", 12, "bold"), text_color="#000").pack(pady=(15,0), anchor="w")
        self.txt_obs = ctk.CTkTextbox(scroll, height=100, border_width=1, border_color=COLOR_AZUL_MARINO,
                                     fg_color=COLOR_BLANCO, text_color="#000")
        self.txt_obs.pack(fill="x", pady=5)
        
        # === ELABORÓ ===
        ctk.CTkLabel(scroll, text="ELABORÓ:", font=("Arial", 12, "bold"), text_color="#000").pack(pady=(15,0), anchor="w")
        elab = ctk.CTkFrame(scroll, fg_color="transparent")
        elab.pack(fill="x", pady=5)
        self.ent_elaboro_nombre = self.crear_campo(elab, "Nombre:", self.usuario_actual['nombre'], 300)
        self.ent_elaboro_cargo = self.crear_campo(elab, "Cargo:", self.usuario_actual['puesto'], 300)
        
        # === BOTONES PRINCIPALES ===
        btns = ctk.CTkFrame(scroll, fg_color="transparent")
        btns.pack(pady=20)
        
        ctk.CTkButton(btns, text="📄 GENERAR PDF", command=self.generar_pdf,
                     fg_color=COLOR_AZUL_MARINO, hover_color=COLOR_ROJO,
                     font=("Arial", 13, "bold"), width=220, height=40).pack(side="left", padx=8)
        
        ctk.CTkButton(btns, text="💾 GUARDAR ORDEN", command=self.procesar_orden,
                     fg_color=COLOR_VERDE, hover_color=COLOR_AZUL_MARINO,
                     font=("Arial", 13, "bold"), width=220, height=40).pack(side="left", padx=8)

    # === MÉTODOS DE ÓRDENES ===
    def crear_campo(self, parent, texto, placeholder, width=None):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(pady=4, fill="x", side="left", padx=5)
        ctk.CTkLabel(frame, text=texto, font=("Arial", 11, "bold"), text_color="#000").pack(anchor="w")
        entry = ctk.CTkEntry(frame, placeholder_text=placeholder, border_color=COLOR_AZUL_MARINO,
                            width=width if width else 200, fg_color=COLOR_BLANCO, text_color="#000")
        entry.pack(fill="x")
        return entry

    def crear_combo(self, parent, texto, opciones):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(pady=4, fill="x")
        ctk.CTkLabel(frame, text=texto, font=("Arial", 11, "bold"), text_color="#000").pack(anchor="w")
        combo = ctk.CTkComboBox(frame, values=opciones, border_color=COLOR_AZUL_MARINO,
                               button_color=COLOR_AZUL_MARINO, width=250)
        combo.set("ESTANDAR")
        combo.pack()
        return combo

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
        
        self.registrar_auditoria(f"Cargó producto: {seleccion}")

    def agregar_componente(self, material="", dimensiones="", piezas_tira=""):
        comp_frame = ctk.CTkFrame(self.componentes_frame, fg_color=COLOR_BLANCO, 
                                border_width=1, border_color="#cccccc", height=40)
        comp_frame.pack(fill="x", pady=2, padx=5)
        comp_frame.pack_propagate(False)
        
        ent_mat = ctk.CTkEntry(comp_frame, placeholder_text="Material",
                            border_color=COLOR_AZUL_MARINO, font=("Arial", 10),
                            fg_color=COLOR_BLANCO, text_color="#000")
        ent_mat.place(relx=0, rely=0.1, relwidth=0.38, relheight=0.8)
        if material:
            ent_mat.insert(0, material)
        
        ent_dim = ctk.CTkEntry(comp_frame, placeholder_text="1978 mm",
                            border_color=COLOR_AZUL_MARINO, font=("Arial", 10),
                            fg_color=COLOR_BLANCO, text_color="#000")
        ent_dim.place(relx=0.4, rely=0.1, relwidth=0.23, relheight=0.8)
        if dimensiones:
            ent_dim.insert(0, dimensiones)
        
        ent_pzas = ctk.CTkEntry(comp_frame, placeholder_text="3",
                               border_color=COLOR_AZUL_MARINO, font=("Arial", 10),
                               fg_color=COLOR_BLANCO, text_color="#000")
        ent_pzas.place(relx=0.65, rely=0.1, relwidth=0.13, relheight=0.8)
        if piezas_tira:
            ent_pzas.insert(0, str(piezas_tira))
        
        ent_tiras = ctk.CTkEntry(comp_frame, placeholder_text="100",
                                border_color=COLOR_AZUL_MARINO, font=("Arial", 10),
                                fg_color=COLOR_BLANCO, text_color="#000")
        ent_tiras.place(relx=0.8, rely=0.1, relwidth=0.15, relheight=0.8)
        
        ctk.CTkButton(comp_frame, text="✕", width=25, height=25,
                     fg_color=COLOR_ROJO, hover_color="#a02020",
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
        for comp in self.componentes[:]:
            comp['frame'].destroy()
        self.componentes.clear()

    def procesar_orden(self):
        if not self.ent_material.get().strip():
            messagebox.showerror("Error", "El material es obligatorio")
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
            "creado_por": self.usuario_actual['id_empleado'],
            "fecha_creacion": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        self.ordenes.append(orden)
        self.guardar_ordenes()
        
        self.registrar_auditoria(
            "Creó orden de fabricación",
            f"Orden: {orden['numero_orden']}, Material: {orden['material']}"
        )
        
        messagebox.showinfo("Éxito", 
                          f"✓ Orden {orden['numero_orden']} guardada.\n\n"
                          f"Material: {orden['material']}\n"
                          f"Cantidad: {orden['piezas_total']} piezas")

    def generar_pdf(self):
        if not self.ent_material.get().strip():
            messagebox.showerror("Error", "Complete los datos básicos")
            return
        
        n_orden = self.ent_orden.get().strip()
        filename = f"pdfs_ordenes/Orden_{n_orden}_{datetime.now():%Y%m%d_%H%M%S}.pdf"
        
        try:
            doc = SimpleDocTemplate(filename, pagesize=letter,
                                   topMargin=0.5*inch, bottomMargin=0.5*inch,
                                   leftMargin=0.5*inch, rightMargin=0.5*inch)
            story = []
            styles = getSampleStyleSheet()
            title_style = ParagraphStyle('T', parent=styles['Title'], fontSize=14,
                                        textColor=colors.HexColor(COLOR_AZUL_MARINO), alignment=TA_CENTER)
            
            story.append(Paragraph("ANDAMIOS Y PROYECTOS TORRES S.A. DE C.V.", title_style))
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
            ]))
            story.append(t)
            story.append(Spacer(1, 0.15*inch))
            
            # Material
            story.append(Paragraph(f"<b>MATERIAL:</b> {self.ent_material.get()}", styles['Normal']))
            t = Table([[f"CLAVE: {self.ent_clave.get()}", f"PIEZAS: {self.ent_piezas_total.get()}"]],
                     colWidths=[3*inch, 3*inch])
            t.setStyle(TableStyle([('GRID', (0,0), (-1,-1), 1, colors.black)]))
            story.append(t)
            story.append(Spacer(1, 0.15*inch))
            
            # Componentes
            if self.componentes:
                comp_data = [['MATERIAL', 'DIMENSIONES', 'PIEZAS X TIRA', 'TIRAS']]
                for c in self.componentes:
                    comp_data.append([c['material'].get(), c['dimensiones'].get(),
                                      c['piezas_tira'].get(), c['tiras'].get()])
                
                t = Table(comp_data, colWidths=[2.5*inch, 2*inch, 1.25*inch, 1.25*inch])
                t.setStyle(TableStyle([
                    ('GRID', (0,0), (-1,-1), 1, colors.black),
                    ('BACKGROUND', (0,0), (-1,0), colors.HexColor(COLOR_AZUL_MARINO)),
                    ('TEXTCOLOR', (0,0), (-1,0), colors.white),
                    ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
                ]))
                story.append(t)
            
            story.append(Spacer(1, 0.15*inch))
            story.append(Paragraph(f"<b>ELABORÓ:</b> {self.ent_elaboro_nombre.get()}", styles['Normal']))
            story.append(Paragraph(f"<b>CARGO:</b> {self.ent_elaboro_cargo.get()}", styles['Normal']))
            
            doc.build(story)
            
            self.registrar_auditoria(f"Generó PDF de orden {n_orden}", filename)
            
            messagebox.showinfo("PDF Generado", f"✓ Generado:\n{filename}")
            
            # Abrir PDF
            if platform.system() == 'Windows':
                os.startfile(filename)
            elif platform.system() == 'Darwin':
                os.system(f'open "{filename}"')
            else:
                os.system(f'xdg-open "{filename}"')
                
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo generar el PDF:\n{e}")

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

    # ==================== OTROS MÓDULOS (PLACEHOLDER) ====================
    def mostrar_gestion_usuarios(self):
        messagebox.showinfo("Info", "Módulo de gestión de usuarios disponible")
    
    def gestion_operarios(self):
        messagebox.showinfo("Info", "Módulo de gestión de operarios disponible")
    
    def dashboard_produccion(self):
        messagebox.showinfo("Dashboard", "Dashboard en desarrollo")
    
    def modulo_calidad(self):
        messagebox.showinfo("Calidad", "Módulo de calidad en desarrollo")
    
    def modulo_reportes(self):
        messagebox.showinfo("Reportes", "Módulo de reportes en desarrollo")
    
    def ver_auditoria(self):
        messagebox.showinfo("Auditoría", "Ver auditoría del sistema")
    
    def modulo_cc_especifico(self, area):
        messagebox.showinfo(f"CC {area}", f"Control de calidad {area}")
    
    def dashboard_area(self, area):
        messagebox.showinfo(f"Dashboard {area}", f"Dashboard de {area}")
    
    def registrar_trabajo(self):
        messagebox.showinfo("Registro", "Registrar trabajo")
    
    def mi_produccion(self):
        messagebox.showinfo("Mi Producción", "Tu producción")

    def limpiar_ventana(self):
        for widget in self.winfo_children():
            widget.destroy()


if __name__ == "__main__":
    app = AppAndamios()
    app.mainloop()
