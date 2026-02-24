import customtkinter as ctk
from tkinter import messagebox
from auth_logic import AuthLogic

# --- CONFIGURACIÓN DE COLORES CORPORATIVOS ANDAMIOS TORRES ---
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# Paleta de colores basada en el logo
COLOR_AZUL_MARINO = "#1a2b4a"  # Azul oscuro del fondo
COLOR_ROJO = "#d32f2f"  # Rojo corporativo
COLOR_GRIS_CLARO = "#e0e0e0"  # Gris claro
COLOR_BLANCO = "#ffffff"
COLOR_AZUL_ACENTO = "#2c3e50"

class AppAndamios(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Andamios Torres - Sistema de Producción")
        self.geometry("500x700")
        self.configure(fg_color=COLOR_AZUL_MARINO)
        self.resizable(False, False)
        
        # Instancia de lógica de autenticación
        self.auth = AuthLogic()
        
        self.mostrar_login()

    # ======================== VISTAS (INTERFAZ GRÁFICA) ========================
    
    def mostrar_login(self):
        """Renderiza la pantalla de login"""
        self.limpiar_ventana()
        
        # Frame principal con efecto de tarjeta
        frame_login = ctk.CTkFrame(self, fg_color=COLOR_AZUL_ACENTO, corner_radius=20)
        frame_login.pack(pady=40, padx=40, fill="both", expand=True)
        
        # Header con logo (espacio para logo)
        header_frame = ctk.CTkFrame(frame_login, fg_color="transparent")
        header_frame.pack(pady=(30, 10))
        
        # Círculo decorativo simulando el engranaje del logo
        ctk.CTkLabel(header_frame, text="⚙", font=("Arial", 60), 
                     text_color=COLOR_GRIS_CLARO).pack()
        
        # Título principal
        ctk.CTkLabel(header_frame, text="ANDAMIOS", font=("Roboto", 32, "bold"),
                     text_color=COLOR_BLANCO).pack()
        ctk.CTkLabel(header_frame, text="TORRES", font=("Roboto", 32, "bold"),
                     text_color=COLOR_ROJO).pack()
        
        ctk.CTkLabel(header_frame, text="Sistema de Producción", 
                     font=("Roboto", 12), text_color=COLOR_GRIS_CLARO).pack(pady=(5,0))
        
        # Línea divisoria
        separador = ctk.CTkFrame(frame_login, height=2, fg_color=COLOR_ROJO)
        separador.pack(fill="x", padx=50, pady=20)
        
        # Campos de entrada
        ctk.CTkLabel(frame_login, text="INICIAR SESIÓN", 
                     font=("Roboto", 18, "bold"), 
                     text_color=COLOR_BLANCO).pack(pady=(10, 20))
        
        self.ent_id = ctk.CTkEntry(
            frame_login, 
            placeholder_text="📋 ID de Empleado", 
            width=320,
            height=45,
            font=("Roboto", 14),
            fg_color=COLOR_AZUL_MARINO,
            border_color=COLOR_ROJO,
            border_width=2
        )
        self.ent_id.pack(pady=10)
        
        self.ent_pass = ctk.CTkEntry(
            frame_login, 
            placeholder_text="🔒 Contraseña", 
            show="●",
            width=320,
            height=45,
            font=("Roboto", 14),
            fg_color=COLOR_AZUL_MARINO,
            border_color=COLOR_ROJO,
            border_width=2
        )
        self.ent_pass.pack(pady=10)
        
        # Botón principal
        ctk.CTkButton(
            frame_login, 
            text="ENTRAR", 
            command=self.ejecutar_login,
            width=320,
            height=45,
            font=("Roboto", 16, "bold"),
            fg_color=COLOR_ROJO,
            hover_color="#b71c1c",
            corner_radius=10
        ).pack(pady=20)
        
        # Botón secundario
        ctk.CTkButton(
            frame_login, 
            text="Registrar Nuevo Usuario",
            command=self.mostrar_registro,
            width=320,
            height=40,
            font=("Roboto", 13),
            fg_color="transparent",
            border_width=2,
            border_color=COLOR_GRIS_CLARO,
            hover_color=COLOR_AZUL_MARINO,
            text_color=COLOR_GRIS_CLARO
        ).pack(pady=10)
        
        # Footer
        ctk.CTkLabel(frame_login, text="© 2024 Andamios Torres S.A. de C.V.", 
                     font=("Roboto", 10), 
                     text_color=COLOR_GRIS_CLARO).pack(side="bottom", pady=20)

    # ======================== VISTA DE REGISTRO ========================
    
    def mostrar_registro(self):
        """Renderiza la pantalla de registro"""
        self.limpiar_ventana()
        self.geometry("500x750")
        
        # Frame principal
        frame_registro = ctk.CTkFrame(self, fg_color=COLOR_AZUL_ACENTO, corner_radius=20)
        frame_registro.pack(pady=30, padx=40, fill="both", expand=True)
        
        # Header
        header_frame = ctk.CTkFrame(frame_registro, fg_color="transparent")
        header_frame.pack(pady=(20, 10))
        
        ctk.CTkLabel(header_frame, text="⚙", font=("Arial", 50), 
                     text_color=COLOR_GRIS_CLARO).pack()
        ctk.CTkLabel(header_frame, text="REGISTRO DE PERSONAL", 
                     font=("Roboto", 22, "bold"),
                     text_color=COLOR_BLANCO).pack(pady=5)
        
        # Línea divisoria
        separador = ctk.CTkFrame(frame_registro, height=2, fg_color=COLOR_ROJO)
        separador.pack(fill="x", padx=50, pady=15)
        
        # Campos de registro
        self.reg_id = ctk.CTkEntry(
            frame_registro, 
            placeholder_text="ID Empleado (10 dígitos)",
            width=320, height=40,
            font=("Roboto", 13),
            fg_color=COLOR_AZUL_MARINO,
            border_color=COLOR_ROJO,
            border_width=2
        )
        self.reg_id.pack(pady=8)
        
        self.reg_nom = ctk.CTkEntry(
            frame_registro, 
            placeholder_text="Nombre Completo",
            width=320, height=40,
            font=("Roboto", 13),
            fg_color=COLOR_AZUL_MARINO,
            border_color=COLOR_ROJO,
            border_width=2
        )
        self.reg_nom.pack(pady=8)
        
        self.reg_puesto = ctk.CTkEntry(
            frame_registro, 
            placeholder_text="Puesto (Ej. Soldador)",
            width=320, height=40,
            font=("Roboto", 13),
            fg_color=COLOR_AZUL_MARINO,
            border_color=COLOR_ROJO,
            border_width=2
        )
        self.reg_puesto.pack(pady=8)
        
        self.reg_rango = ctk.CTkComboBox(
            frame_registro,
            values=["Administrativo", "Ingeniero", "Ayudante_Soldador"],
            width=320, height=40,
            font=("Roboto", 13),
            fg_color=COLOR_AZUL_MARINO,
            border_color=COLOR_ROJO,
            button_color=COLOR_ROJO,
            button_hover_color="#b71c1c"
        )
        self.reg_rango.pack(pady=8)
        
        self.reg_correo = ctk.CTkEntry(
            frame_registro, 
            placeholder_text="Correo Institucional",
            width=320, height=40,
            font=("Roboto", 13),
            fg_color=COLOR_AZUL_MARINO,
            border_color=COLOR_ROJO,
            border_width=2
        )
        self.reg_correo.pack(pady=8)
        
        self.reg_pass = ctk.CTkEntry(
            frame_registro, 
            placeholder_text="Crear Contraseña",
            show="●",
            width=320, height=40,
            font=("Roboto", 13),
            fg_color=COLOR_AZUL_MARINO,
            border_color=COLOR_ROJO,
            border_width=2
        )
        self.reg_pass.pack(pady=8)
        
        # Botones
        ctk.CTkButton(
            frame_registro, 
            text="FINALIZAR REGISTRO",
            command=self.ejecutar_registro,
            width=320, height=45,
            font=("Roboto", 15, "bold"),
            fg_color=COLOR_ROJO,
            hover_color="#b71c1c",
            corner_radius=10
        ).pack(pady=20)
        
        ctk.CTkButton(
            frame_registro, 
            text="← Volver al Login",
            command=self.volver_login,
            width=320, height=40,
            font=("Roboto", 13),
            fg_color="transparent",
            border_width=2,
            border_color=COLOR_GRIS_CLARO,
            hover_color=COLOR_AZUL_MARINO,
            text_color=COLOR_GRIS_CLARO
        ).pack()

    def volver_login(self):
        """Regresa a la pantalla de login"""
        self.geometry("500x700")
        self.mostrar_login()

    # ======================== CONTROLADORES (LÓGICA + UI) ========================
    
    def ejecutar_login(self):
        """Procesa el login y muestra respuesta en la UI"""
        id_user = self.ent_id.get().strip()
        password = self.ent_pass.get()
        
        if not id_user or not password:
            messagebox.showwarning("Campos Vacíos", "Por favor completa todos los campos")
            return
        
        # Llamar a la lógica de autenticación
        resultado = self.auth.login(id_user, password)
        
        if resultado['success']:
            messagebox.showinfo("✓ Acceso Concedido", 
                f"Bienvenido/a {resultado['user']['nombre']}\n\n"
                f"Rango: {resultado['user']['rango']}\n"
                f"Puesto: {resultado['user']['puesto']}")
            # Aquí irían las acciones posteriores (ir al dashboard, etc.)
        elif resultado['bloqueado']:
            messagebox.showerror("🔒 Cuenta Bloqueada", 
                "Tu cuenta ha sido bloqueada por seguridad.\n\n"
                "Contacta al Subdirector General.")
        else:
            messagebox.showerror("✗ Error de Autenticación", resultado['message'])


    def ejecutar_registro(self):
        """Procesa el registro de nuevo usuario"""
        id_emp = self.reg_id.get().strip()
        nombre = self.reg_nom.get().strip()
        puesto = self.reg_puesto.get().strip()
        rango = self.reg_rango.get()
        correo = self.reg_correo.get().strip()
        password = self.reg_pass.get()
        
        # Validaciones básicas
        if not all([id_emp, nombre, puesto, rango, password]):
            messagebox.showwarning("Campos Vacíos", "Por favor completa todos los campos requeridos")
            return
        
        if len(id_emp) != 10 or not id_emp.isdigit():
            messagebox.showwarning("ID Inválido", "El ID debe tener 10 dígitos")
            return
        
        if len(password) < 4:
            messagebox.showwarning("Contraseña Débil", "La contraseña debe tener al menos 4 caracteres")
            return
        
        # Llamar a la lógica de registro
        resultado = self.auth.registrar_usuario(id_emp, nombre, puesto, rango, password, correo)
        
        if resultado['success']:
            messagebox.showinfo("✓ Registro Exitoso",
                f"Usuario creado correctamente.\n\n"
                f"🔑 TU TOKEN DE ACCESO:\n{resultado['token']}\n\n"
                f"⚠ Guárdalo - Válido por 24 horas")
            self.volver_login()
        else:
            messagebox.showerror("Error en Registro", resultado['message'])

    def limpiar_ventana(self):
        """Limpia todos los widgets de la ventana"""
        for widget in self.winfo_children():
            widget.destroy()

if __name__ == "__main__":
    app = AppAndamios()
    app.mainloop()