import customtkinter as ctk
from tkinter import messagebox, ttk
import mysql.connector
import hashlib
import uuid
from datetime import datetime, timedelta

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

class AppAndamios(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Andamios Torres - Sistema de Producción")
        self.geometry("500x700")
        self.configure(fg_color=COLOR_AZUL_MARINO)
        self.resizable(False, False)
        self.usuario_actual = None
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
        
        # Header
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

    # ==================== MENÚ PRINCIPAL ====================
    def mostrar_menu_principal(self):
        self.limpiar_ventana()
        self.geometry("800x600")
        
        # Header con info del usuario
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
        
        # NIVEL 1: Subdirector e Ingeniero - ACCESO TOTAL
        if nivel == 1:
            self.crear_boton_menu(menu_frame, "👥 Gestión de Usuarios", 
                                 self.mostrar_gestion_usuarios, 0, 0)
            self.crear_boton_menu(menu_frame, "📊 Dashboard Producción", 
                                 self.dashboard_produccion, 0, 1)
            self.crear_boton_menu(menu_frame, "✅ Control de Calidad", 
                                 self.modulo_calidad, 1, 0)
            self.crear_boton_menu(menu_frame, "📈 Reportes Generales", 
                                 self.modulo_reportes, 1, 1)
            self.crear_boton_menu(menu_frame, "🔍 Auditoría del Sistema", 
                                 self.ver_auditoria, 2, 0)
            self.crear_boton_menu(menu_frame, "⚙ Configuración", 
                                 self.modulo_configuracion, 2, 1)
        
        # NIVEL 2: Jefe de Producción
        elif nivel == 2:
            self.crear_boton_menu(menu_frame, "👷 Gestión de Operarios", 
                                 self.gestion_operarios, 0, 0)
            self.crear_boton_menu(menu_frame, "📊 Dashboard Producción", 
                                 self.dashboard_produccion, 0, 1)
            self.crear_boton_menu(menu_frame, "✅ Ver Control de Calidad", 
                                 self.modulo_calidad_solo_lectura, 1, 0)
            self.crear_boton_menu(menu_frame, "📈 Reportes de Producción", 
                                 self.modulo_reportes, 1, 1)
        
        # NIVEL 3: Encargados de CC
        elif nivel == 3:
            area = rango.split('_')[-1]  # Corte, Pintura, Soldadura
            self.crear_boton_menu(menu_frame, f"✅ Control de Calidad - {area}", 
                                 lambda: self.modulo_cc_especifico(area), 0, 0)
            self.crear_boton_menu(menu_frame, f"📊 Dashboard {area}", 
                                 lambda: self.dashboard_area(area), 0, 1)
            self.crear_boton_menu(menu_frame, f"📈 Reportes {area}", 
                                 lambda: self.reportes_area(area), 1, 0)
        
        # NIVEL 4: Operarios
        else:
            self.crear_boton_menu(menu_frame, "📝 Registrar Trabajo", 
                                 self.registrar_trabajo, 0, 0)
            self.crear_boton_menu(menu_frame, "📊 Mi Producción", 
                                 self.mi_produccion, 0, 1)
            self.crear_boton_menu(menu_frame, "📈 Mis Reportes", 
                                 self.mis_reportes, 1, 0)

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

    # ==================== GESTIÓN DE USUARIOS (NIVEL 1) ====================
    def mostrar_gestion_usuarios(self):
        self.limpiar_ventana()
        self.geometry("1000x700")
        
        # Header
        header = ctk.CTkFrame(self, fg_color=COLOR_AZUL_ACENTO)
        header.pack(fill="x", padx=20, pady=20)
        
        ctk.CTkLabel(header, text="👥 GESTIÓN DE USUARIOS", 
                     font=("Roboto", 24, "bold"), 
                     text_color=COLOR_BLANCO).pack(pady=15)
        
        # Botones de acción
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkButton(btn_frame, text="➕ Nuevo Usuario", 
                     command=self.agregar_usuario,
                     fg_color=COLOR_VERDE, width=150).pack(side="left", padx=5)
        
        ctk.CTkButton(btn_frame, text="🔄 Actualizar Lista", 
                     command=self.actualizar_lista_usuarios,
                     width=150).pack(side="left", padx=5)
        
        ctk.CTkButton(btn_frame, text="← Volver", 
                     command=self.mostrar_menu_principal,
                     fg_color=COLOR_ROJO, width=150).pack(side="right", padx=5)
        
        # Tabla de usuarios
        tabla_frame = ctk.CTkFrame(self)
        tabla_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Crear Treeview
        columns = ("ID", "Nombre", "Puesto", "Rango", "Estatus", "Último Acceso")
        self.tree_usuarios = ttk.Treeview(tabla_frame, columns=columns, show="headings", height=15)
        
        for col in columns:
            self.tree_usuarios.heading(col, text=col)
            self.tree_usuarios.column(col, width=150)
        
        scrollbar = ttk.Scrollbar(tabla_frame, orient="vertical", command=self.tree_usuarios.yview)
        self.tree_usuarios.configure(yscrollcommand=scrollbar.set)
        
        self.tree_usuarios.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Botones de acciones sobre usuario seleccionado
        acciones_frame = ctk.CTkFrame(self, fg_color="transparent")
        acciones_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkButton(acciones_frame, text="✏ Editar", 
                     command=self.editar_usuario_seleccionado,
                     width=120).pack(side="left", padx=5)
        
        ctk.CTkButton(acciones_frame, text="🗑 Eliminar", 
                     command=self.eliminar_usuario_seleccionado,
                     fg_color=COLOR_ROJO, width=120).pack(side="left", padx=5)
        
        ctk.CTkButton(acciones_frame, text="🔓 Desbloquear", 
                     command=self.desbloquear_usuario_seleccionado,
                     width=120).pack(side="left", padx=5)
        
        self.actualizar_lista_usuarios()

    def actualizar_lista_usuarios(self):
        # Limpiar tabla
        for item in self.tree_usuarios.get_children():
            self.tree_usuarios.delete(item)
        
        conn = self.obtener_conexion()
        if not conn: return
        
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT id_empleado, nombre, puesto, rango, estatus, ultimo_acceso 
            FROM usuarios 
            ORDER BY nivel_acceso, nombre
        """)
        
        for user in cursor.fetchall():
            ultimo = user['ultimo_acceso'].strftime("%Y-%m-%d %H:%M") if user['ultimo_acceso'] else "Nunca"
            self.tree_usuarios.insert("", "end", values=(
                user['id_empleado'],
                user['nombre'],
                user['puesto'],
                user['rango'].replace('_', ' '),
                user['estatus'],
                ultimo
            ))
        
        conn.close()

    def agregar_usuario(self):
        ventana = ctk.CTkToplevel(self)
        ventana.title("Agregar Nuevo Usuario")
        ventana.geometry("500x650")
        ventana.configure(fg_color=COLOR_AZUL_MARINO)
        
        ctk.CTkLabel(ventana, text="NUEVO USUARIO", 
                     font=("Roboto", 20, "bold")).pack(pady=20)
        
        # Campos
        campos = {}
        
        campos['id'] = self.crear_campo_entrada(ventana, "ID Empleado (10 dígitos)")
        campos['nombre'] = self.crear_campo_entrada(ventana, "Nombre Completo")
        campos['puesto'] = self.crear_campo_entrada(ventana, "Puesto")
        
        ctk.CTkLabel(ventana, text="Rango:").pack()
        campos['rango'] = ctk.CTkComboBox(
            ventana,
            values=list(ROLES_NIVEL.keys()),
            width=320
        )
        campos['rango'].pack(pady=5)
        
        campos['correo'] = self.crear_campo_entrada(ventana, "Correo Institucional")
        campos['password'] = self.crear_campo_entrada(ventana, "Contraseña", show="●")
        
        def guardar():
            try:
                conn = self.obtener_conexion()
                cursor = conn.cursor()
                
                rango = campos['rango'].get()
                pw_hash = hashlib.sha256(campos['password'].get().encode()).hexdigest()
                nivel = ROLES_NIVEL[rango]
                
                cursor.execute("""
                    INSERT INTO usuarios 
                    (id_empleado, nombre, puesto, rango, nivel_acceso, password_hash, correo_institucional, creado_por)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """, (
                    campos['id'].get(), campos['nombre'].get(), campos['puesto'].get(),
                    rango, nivel, pw_hash, campos['correo'].get(), self.usuario_actual['id_empleado']
                ))
                
                conn.commit()
                conn.close()
                
                self.registrar_auditoria(f"Creó usuario: {campos['nombre'].get()} ({campos['id'].get()})")
                messagebox.showinfo("✓ Éxito", "Usuario creado correctamente")
                ventana.destroy()
                self.actualizar_lista_usuarios()
                
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo crear el usuario:\n{e}")
        
        ctk.CTkButton(ventana, text="GUARDAR USUARIO", command=guardar,
                     fg_color=COLOR_VERDE, width=320, height=45).pack(pady=20)

    def crear_campo_entrada(self, parent, placeholder, show=None):
        entry = ctk.CTkEntry(parent, placeholder_text=placeholder, width=320, show=show)
        entry.pack(pady=5)
        return entry

    def eliminar_usuario_seleccionado(self):
        seleccion = self.tree_usuarios.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Selecciona un usuario")
            return
        
        item = self.tree_usuarios.item(seleccion[0])
        id_usuario = item['values'][0]
        nombre = item['values'][1]
        
        if messagebox.askyesno("Confirmar", f"¿Eliminar a {nombre}?"):
            conn = self.obtener_conexion()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM usuarios WHERE id_empleado = %s", (id_usuario,))
            conn.commit()
            conn.close()
            
            self.registrar_auditoria(f"Eliminó usuario: {nombre} ({id_usuario})")
            messagebox.showinfo("✓", "Usuario eliminado")
            self.actualizar_lista_usuarios()

    def desbloquear_usuario_seleccionado(self):
        seleccion = self.tree_usuarios.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Selecciona un usuario")
            return
        
        item = self.tree_usuarios.item(seleccion[0])
        id_usuario = item['values'][0]
        nombre = item['values'][1]
        
        conn = self.obtener_conexion()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE usuarios 
            SET estatus = 'Activo', intentos_fallidos = 0 
            WHERE id_empleado = %s
        """, (id_usuario,))
        conn.commit()
        conn.close()
        
        self.registrar_auditoria(f"Desbloqueó usuario: {nombre} ({id_usuario})")
        messagebox.showinfo("✓", f"Usuario {nombre} desbloqueado")
        self.actualizar_lista_usuarios()

    def editar_usuario_seleccionado(self):
        messagebox.showinfo("Info", "Función de edición en desarrollo")

    # ==================== GESTIÓN DE OPERARIOS (NIVEL 2 - JEFE PRODUCCIÓN) ====================
    def gestion_operarios(self):
        self.limpiar_ventana()
        self.geometry("1000x700")
        
        header = ctk.CTkFrame(self, fg_color=COLOR_AZUL_ACENTO)
        header.pack(fill="x", padx=20, pady=20)
        
        ctk.CTkLabel(header, text="👷 GESTIÓN DE OPERARIOS", 
                     font=("Roboto", 24, "bold"), 
                     text_color=COLOR_BLANCO).pack(pady=15)
        
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkButton(btn_frame, text="➕ Nuevo Operario", 
                     command=self.agregar_operario,
                     fg_color=COLOR_VERDE, width=150).pack(side="left", padx=5)
        
        ctk.CTkButton(btn_frame, text="← Volver", 
                     command=self.mostrar_menu_principal,
                     fg_color=COLOR_ROJO, width=150).pack(side="right", padx=5)
        
        # Tabla solo de operarios
        tabla_frame = ctk.CTkFrame(self)
        tabla_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        columns = ("ID", "Nombre", "Puesto", "Rango", "Estatus")
        self.tree_operarios = ttk.Treeview(tabla_frame, columns=columns, show="headings", height=15)
        
        for col in columns:
            self.tree_operarios.heading(col, text=col)
        
        self.tree_operarios.pack(fill="both", expand=True)
        
        acciones_frame = ctk.CTkFrame(self, fg_color="transparent")
        acciones_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkButton(acciones_frame, text="🗑 Eliminar Operario", 
                     command=self.eliminar_operario_seleccionado,
                     fg_color=COLOR_ROJO, width=150).pack(side="left", padx=5)
        
        self.actualizar_lista_operarios()

    def actualizar_lista_operarios(self):
        for item in self.tree_operarios.get_children():
            self.tree_operarios.delete(item)
        
        conn = self.obtener_conexion()
        cursor = conn.cursor(dictionary=True)
        
        # Solo operarios (nivel 4)
        cursor.execute("""
            SELECT id_empleado, nombre, puesto, rango, estatus 
            FROM usuarios 
            WHERE nivel_acceso = 4
            ORDER BY nombre
        """)
        
        for user in cursor.fetchall():
            self.tree_operarios.insert("", "end", values=(
                user['id_empleado'],
                user['nombre'],
                user['puesto'],
                user['rango'].replace('_', ' '),
                user['estatus']
            ))
        
        conn.close()

    def agregar_operario(self):
        ventana = ctk.CTkToplevel(self)
        ventana.title("Agregar Operario")
        ventana.geometry("500x550")
        ventana.configure(fg_color=COLOR_AZUL_MARINO)
        
        ctk.CTkLabel(ventana, text="NUEVO OPERARIO", 
                     font=("Roboto", 20, "bold")).pack(pady=20)
        
        campos = {}
        campos['id'] = self.crear_campo_entrada(ventana, "ID Empleado")
        campos['nombre'] = self.crear_campo_entrada(ventana, "Nombre Completo")
        campos['puesto'] = self.crear_campo_entrada(ventana, "Puesto")
        
        ctk.CTkLabel(ventana, text="Categoría:").pack()
        campos['rango'] = ctk.CTkComboBox(
            ventana,
            values=OPERARIOS,  # Solo operarios
            width=320
        )
        campos['rango'].pack(pady=5)
        
        campos['password'] = self.crear_campo_entrada(ventana, "Contraseña", show="●")
        
        def guardar():
            try:
                conn = self.obtener_conexion()
                cursor = conn.cursor()
                
                pw_hash = hashlib.sha256(campos['password'].get().encode()).hexdigest()
                
                cursor.execute("""
                    INSERT INTO usuarios 
                    (id_empleado, nombre, puesto, rango, nivel_acceso, password_hash, creado_por)
                    VALUES (%s, %s, %s, %s, 4, %s, %s)
                """, (
                    campos['id'].get(), campos['nombre'].get(), campos['puesto'].get(),
                    campos['rango'].get(), pw_hash, self.usuario_actual['id_empleado']
                ))
                
                conn.commit()
                conn.close()
                
                self.registrar_auditoria(f"Creó operario: {campos['nombre'].get()}")
                messagebox.showinfo("✓ Éxito", "Operario creado correctamente")
                ventana.destroy()
                self.actualizar_lista_operarios()
                
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo crear:\n{e}")
        
        ctk.CTkButton(ventana, text="GUARDAR", command=guardar,
                     fg_color=COLOR_VERDE, width=320, height=45).pack(pady=20)

    def eliminar_operario_seleccionado(self):
        seleccion = self.tree_operarios.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Selecciona un operario")
            return
        
        item = self.tree_operarios.item(seleccion[0])
        id_usuario = item['values'][0]
        nombre = item['values'][1]
        
        if messagebox.askyesno("Confirmar", f"¿Eliminar a {nombre}?"):
            conn = self.obtener_conexion()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM usuarios WHERE id_empleado = %s", (id_usuario,))
            conn.commit()
            conn.close()
            
            self.registrar_auditoria(f"Eliminó operario: {nombre}")
            messagebox.showinfo("✓", "Operario eliminado")
            self.actualizar_lista_operarios()

    # ==================== MÓDULOS PLACEHOLDER ====================
    def dashboard_produccion(self):
        messagebox.showinfo("Dashboard", "Módulo de producción en desarrollo")
    
    def modulo_calidad(self):
        messagebox.showinfo("Calidad", "Módulo de control de calidad en desarrollo")
    
    def modulo_calidad_solo_lectura(self):
        messagebox.showinfo("Calidad", "Vista de solo lectura - En desarrollo")
    
    def modulo_reportes(self):
        messagebox.showinfo("Reportes", "Módulo de reportes en desarrollo")
    
    def modulo_configuracion(self):
        messagebox.showinfo("Configuración", "Módulo de configuración en desarrollo")
    
    def modulo_cc_especifico(self, area):
        messagebox.showinfo(f"CC {area}", f"Control de calidad {area} - En desarrollo")
    
    def dashboard_area(self, area):
        messagebox.showinfo(f"Dashboard {area}", f"Dashboard de {area} - En desarrollo")
    
    def reportes_area(self, area):
        messagebox.showinfo(f"Reportes {area}", f"Reportes de {area} - En desarrollo")
    
    def registrar_trabajo(self):
        messagebox.showinfo("Registro", "Módulo de registro de trabajo - En desarrollo")
    
    def mi_produccion(self):
        messagebox.showinfo("Mi Producción", "Tu producción - En desarrollo")
    
    def mis_reportes(self):
        messagebox.showinfo("Mis Reportes", "Tus reportes - En desarrollo")

    def ver_auditoria(self):
        self.limpiar_ventana()
        self.geometry("1000x700")
        
        header = ctk.CTkFrame(self, fg_color=COLOR_AZUL_ACENTO)
        header.pack(fill="x", padx=20, pady=20)
        
        ctk.CTkLabel(header, text="🔍 AUDITORÍA DEL SISTEMA", 
                     font=("Roboto", 24, "bold"), 
                     text_color=COLOR_BLANCO).pack(pady=15)
        
        ctk.CTkButton(self, text="← Volver", 
                     command=self.mostrar_menu_principal,
                     fg_color=COLOR_ROJO, width=150).pack(anchor="e", padx=20)
        
        # Tabla de auditoría
        tabla_frame = ctk.CTkFrame(self)
        tabla_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        columns = ("Fecha/Hora", "Usuario", "Acción", "Detalles")
        tree = ttk.Treeview(tabla_frame, columns=columns, show="headings", height=20)
        
        tree.heading("Fecha/Hora", text="Fecha/Hora")
        tree.heading("Usuario", text="Usuario")
        tree.heading("Acción", text="Acción")
        tree.heading("Detalles", text="Detalles")
        
        tree.column("Fecha/Hora", width=150)
        tree.column("Usuario", width=120)
        tree.column("Acción", width=200)
        tree.column("Detalles", width=400)
        
        tree.pack(fill="both", expand=True)
        
        # Cargar datos
        conn = self.obtener_conexion()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT a.fecha_hora, u.nombre, a.accion, a.detalles
            FROM auditoria a
            JOIN usuarios u ON a.id_empleado = u.id_empleado
            ORDER BY a.fecha_hora DESC
            LIMIT 1000
        """)
        
        for reg in cursor.fetchall():
            tree.insert("", "end", values=(
                reg['fecha_hora'].strftime("%Y-%m-%d %H:%M:%S"),
                reg['nombre'],
                reg['accion'],
                reg['detalles'] or ""
            ))
        
        conn.close()

    def limpiar_ventana(self):
        for widget in self.winfo_children():
            widget.destroy()

if __name__ == "__main__":
    app = AppAndamios()
    app.mainloop()
