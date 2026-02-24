import customtkinter as ctk
from tkinter import messagebox
from PIL import Image
import os
from auth_logic import AuthLogic

# --- CONFIGURACIÓN DE COLORES CORPORATIVOS ANDAMIOS TORRES ---fghcgjcgjcgjcgjygy
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

COLOR_AZUL_MARINO  = "#1a2b4a"
COLOR_ROJO         = "#d32f2f"
COLOR_GRIS_CLARO   = "#e0e0e0"
COLOR_BLANCO       = "#ffffff"
COLOR_AZUL_ACENTO  = "#2c3e50"
COLOR_VERDE        = "#2e7d32"
COLOR_AMARILLO     = "#f9a825"

# Ruta de la mascota — coloca "mascota.jpeg" en la misma carpeta que este script
MASCOTA_PATH = os.path.join(os.path.dirname(__file__), "mascota.jpeg")


class AppAndamios(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Andamios Torres - Sistema de Producción")
        self.geometry("500x820")
        self.configure(fg_color=COLOR_AZUL_MARINO)
        self.resizable(False, False)

        self.auth = AuthLogic()

        self._img_grande  = self._cargar_mascota(170)
        self._img_pequena = self._cargar_mascota(90)

        self.mostrar_login()

    # ======================== HELPERS IMAGEN ========================

    def _cargar_mascota(self, size: int):
        try:
            img = Image.open(MASCOTA_PATH)
            return ctk.CTkImage(light_image=img, dark_image=img, size=(size, size))
        except Exception:
            return None

    # ======================== HELPERS UI ========================

    def _header(self, parent, img):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(pady=(22, 0))
        if img:
            ctk.CTkLabel(frame, image=img, text="").pack()
        else:
            ctk.CTkLabel(frame, text="⚙", font=("Arial", 50),
                         text_color=COLOR_GRIS_CLARO).pack()
        ctk.CTkLabel(frame, text="ANDAMIOS Y PROYECTOS",
                     font=("Roboto", 18, "bold"),
                     text_color=COLOR_BLANCO).pack(pady=(6, 0))
        ctk.CTkLabel(frame, text="TORRES",
                     font=("Roboto", 26, "bold"),
                     text_color=COLOR_ROJO).pack()
        ctk.CTkLabel(frame, text="Sistema de Producción",
                     font=("Roboto", 11),
                     text_color=COLOR_GRIS_CLARO).pack(pady=(2, 0))

    def _separador(self, parent):
        ctk.CTkFrame(parent, height=2, fg_color=COLOR_ROJO).pack(
            fill="x", padx=50, pady=16)

    def _entry_std(self, parent, placeholder, show=None, border_color=None):
        e = ctk.CTkEntry(
            parent,
            placeholder_text=placeholder,
            width=320, height=45,
            font=("Roboto", 14),
            fg_color=COLOR_AZUL_MARINO,
            border_color=border_color or COLOR_ROJO,
            border_width=2,
            **({"show": show} if show else {})
        )
        e.pack(pady=8)
        return e

    def _btn_principal(self, parent, texto, cmd):
        ctk.CTkButton(
            parent, text=texto, command=cmd,
            width=320, height=45,
            font=("Roboto", 16, "bold"),
            fg_color=COLOR_ROJO,
            hover_color="#b71c1c",
            corner_radius=10
        ).pack(pady=16)

    def _btn_secundario(self, parent, texto, cmd):
        ctk.CTkButton(
            parent, text=texto, command=cmd,
            width=320, height=40,
            font=("Roboto", 13),
            fg_color="transparent",
            border_width=2,
            border_color=COLOR_GRIS_CLARO,
            hover_color=COLOR_AZUL_MARINO,
            text_color=COLOR_GRIS_CLARO
        ).pack(pady=5)

    def _footer(self, parent):
        ctk.CTkLabel(parent,
                     text="© 2024 Andamios y Proyectos Torres S.A. de C.V.",
                     font=("Roboto", 9),
                     text_color=COLOR_GRIS_CLARO).pack(side="bottom", pady=14)

    def limpiar_ventana(self):
        for w in self.winfo_children():
            w.destroy()

    # ======================== PANTALLA: LOGIN ========================

    def mostrar_login(self):
        self.limpiar_ventana()
        self.geometry("500x820")

        frame = ctk.CTkFrame(self, fg_color=COLOR_AZUL_ACENTO, corner_radius=20)
        frame.pack(pady=28, padx=40, fill="both", expand=True)

        self._header(frame, self._img_grande)
        self._separador(frame)

        ctk.CTkLabel(frame, text="INICIAR SESIÓN",
                     font=("Roboto", 18, "bold"),
                     text_color=COLOR_BLANCO).pack(pady=(0, 8))

        self.ent_id   = self._entry_std(frame, "👤  Usuario")
        self.ent_pass = self._entry_std(frame, "🔒  Contraseña", show="●")

        # ── Enlace "¿Olvidaste tu contraseña?" ──
        ctk.CTkButton(
            frame,
            text="¿Olvidaste tu contraseña?",
            command=self.mostrar_restablecer,
            width=320, height=28,
            font=("Roboto", 12, "underline"),
            fg_color="transparent",
            hover_color=COLOR_AZUL_ACENTO,
            text_color=COLOR_AMARILLO,
            cursor="hand2"
        ).pack(pady=(0, 4))

        self._btn_principal(frame, "ENTRAR", self.ejecutar_login)
        self._btn_secundario(frame, "Registrar Nuevo Usuario", self.mostrar_registro)
        self._footer(frame)

    # ======================== PANTALLA: RESTABLECER CONTRASEÑA ========================

    def mostrar_restablecer(self):
        """Pantalla de restablecimiento en 2 pasos:
           Paso 1 → validar usuario + token
           Paso 2 → ingresar nueva contraseña
        """
        self.limpiar_ventana()
        self.geometry("500x820")

        self._reset_paso    = 1
        self._reset_usuario = None

        self._frame_reset = ctk.CTkFrame(self, fg_color=COLOR_AZUL_ACENTO, corner_radius=20)
        self._frame_reset.pack(pady=28, padx=40, fill="both", expand=True)

        self._header(self._frame_reset, self._img_pequena)
        self._separador(self._frame_reset)

        # ── Ícono de paso ──
        self._lbl_paso_icono = ctk.CTkLabel(
            self._frame_reset, text="🔑",
            font=("Arial", 36))
        self._lbl_paso_icono.pack()

        self._lbl_titulo_reset = ctk.CTkLabel(
            self._frame_reset,
            text="RESTABLECER CONTRASEÑA",
            font=("Roboto", 17, "bold"),
            text_color=COLOR_BLANCO)
        self._lbl_titulo_reset.pack(pady=(4, 0))

        self._lbl_instruccion = ctk.CTkLabel(
            self._frame_reset,
            text="Ingresa tu usuario y el token de 4 dígitos\nque recibiste al registrarte.",
            font=("Roboto", 12),
            text_color=COLOR_GRIS_CLARO,
            justify="center")
        self._lbl_instruccion.pack(pady=(4, 12))

        # Indicador de pasos
        self._lbl_paso_num = ctk.CTkLabel(
            self._frame_reset,
            text="Paso 1 de 2",
            font=("Roboto", 11, "bold"),
            text_color=COLOR_AMARILLO)
        self._lbl_paso_num.pack()

        # Contenedor del formulario dinámico
        self._form_reset = ctk.CTkFrame(self._frame_reset, fg_color="transparent")
        self._form_reset.pack(fill="x", pady=4)

        self._render_paso1()

        self._btn_reset_accion = ctk.CTkButton(
            self._frame_reset,
            text="VERIFICAR TOKEN",
            command=self._procesar_reset,
            width=320, height=45,
            font=("Roboto", 16, "bold"),
            fg_color=COLOR_ROJO,
            hover_color="#b71c1c",
            corner_radius=10
        )
        self._btn_reset_accion.pack(pady=(16, 6))

        # ── Botón SIEMPRE visible: regresar al login ──
        ctk.CTkButton(
            self._frame_reset,
            text="← Regresar al Login",
            command=self.mostrar_login,
            width=320, height=42,
            font=("Roboto", 14, "bold"),
            fg_color="#37474f",
            hover_color="#263238",
            text_color=COLOR_BLANCO,
            corner_radius=10
        ).pack(pady=(0, 18))

        self._footer(self._frame_reset)

    def _render_paso1(self):
        """Formulario: usuario + token."""
        for w in self._form_reset.winfo_children():
            w.destroy()

        self._rst_usuario = ctk.CTkEntry(
            self._form_reset,
            placeholder_text="👤  Usuario",
            width=320, height=45,
            font=("Roboto", 14),
            fg_color=COLOR_AZUL_MARINO,
            border_color=COLOR_ROJO,
            border_width=2
        )
        self._rst_usuario.pack(pady=8)

        self._rst_token = ctk.CTkEntry(
            self._form_reset,
            placeholder_text="🔑  Token de 4 dígitos",
            width=320, height=45,
            font=("Roboto", 14),
            fg_color=COLOR_AZUL_MARINO,
            border_color=COLOR_ROJO,
            border_width=2
        )
        self._rst_token.pack(pady=8)

    def _render_paso2(self):
        """Formulario: nueva contraseña + confirmación."""
        for w in self._form_reset.winfo_children():
            w.destroy()

        self._lbl_paso_icono.configure(text="✅")
        self._lbl_titulo_reset.configure(text="NUEVA CONTRASEÑA")
        self._lbl_instruccion.configure(
            text=f"Token verificado ✓\nEscribe la nueva contraseña para:\n{self._reset_usuario}")
        self._lbl_paso_num.configure(text="Paso 2 de 2")
        self._btn_reset_accion.configure(text="GUARDAR CONTRASEÑA",
                                         fg_color=COLOR_VERDE,
                                         hover_color="#1b5e20")

        self._rst_nueva = ctk.CTkEntry(
            self._form_reset,
            placeholder_text="🔒  Nueva contraseña",
            show="●",
            width=320, height=45,
            font=("Roboto", 14),
            fg_color=COLOR_AZUL_MARINO,
            border_color=COLOR_VERDE,
            border_width=2
        )
        self._rst_nueva.pack(pady=8)

        self._rst_confirma = ctk.CTkEntry(
            self._form_reset,
            placeholder_text="🔒  Confirmar contraseña",
            show="●",
            width=320, height=45,
            font=("Roboto", 14),
            fg_color=COLOR_AZUL_MARINO,
            border_color=COLOR_VERDE,
            border_width=2
        )
        self._rst_confirma.pack(pady=8)

    def _procesar_reset(self):
        if self._reset_paso == 1:
            usuario = self._rst_usuario.get().strip()
            token   = self._rst_token.get().strip()

            if not usuario or not token:
                messagebox.showwarning("Campos Vacíos", "Completa usuario y token.")
                return

            resultado = self.auth.verificar_token(usuario, token)
            if resultado['success']:
                self._reset_usuario = usuario
                self._reset_paso    = 2
                self._render_paso2()
            else:
                messagebox.showerror("Token Inválido", resultado['message'])

        elif self._reset_paso == 2:
            nueva    = self._rst_nueva.get()
            confirma = self._rst_confirma.get()

            if not nueva or not confirma:
                messagebox.showwarning("Campos Vacíos", "Completa ambos campos.")
                return
            if nueva != confirma:
                messagebox.showerror("No Coinciden",
                                     "Las contraseñas no coinciden. Intenta de nuevo.")
                return
            if len(nueva) < 4:
                messagebox.showwarning("Contraseña Débil",
                                       "Mínimo 4 caracteres.")
                return

            resultado = self.auth.cambiar_password(self._reset_usuario, nueva)
            if resultado['success']:
                messagebox.showinfo(
                    "✅ Contraseña Actualizada",
                    "Contraseña cambiada exitosamente.\n\n"
                    "Ya puedes iniciar sesión con tu nueva contraseña.")
                self.mostrar_login()
            else:
                messagebox.showerror("Error", resultado['message'])

    # ======================== PANTALLA: REGISTRO ========================

    def mostrar_registro(self):
        self.limpiar_ventana()
        self.geometry("500x960")

        frame = ctk.CTkFrame(self, fg_color=COLOR_AZUL_ACENTO, corner_radius=20)
        frame.pack(pady=20, padx=40, fill="both", expand=True)

        self._header(frame, self._img_pequena)
        self._separador(frame)

        ctk.CTkLabel(frame, text="REGISTRO DE PERSONAL",
                     font=("Roboto", 18, "bold"),
                     text_color=COLOR_BLANCO).pack(pady=(0, 10))

        entry_cfg = dict(width=320, height=40, font=("Roboto", 13),
                         fg_color=COLOR_AZUL_MARINO,
                         border_color=COLOR_ROJO, border_width=2)

        self.reg_usuario = ctk.CTkEntry(frame, placeholder_text="Nombre de usuario", **entry_cfg)
        self.reg_usuario.pack(pady=6)
        self.reg_nombre  = ctk.CTkEntry(frame, placeholder_text="Nombre(s)", **entry_cfg)
        self.reg_nombre.pack(pady=6)
        self.reg_ap      = ctk.CTkEntry(frame, placeholder_text="Apellido Paterno", **entry_cfg)
        self.reg_ap.pack(pady=6)
        self.reg_am      = ctk.CTkEntry(frame, placeholder_text="Apellido Materno", **entry_cfg)
        self.reg_am.pack(pady=6)
        self.reg_fecha   = ctk.CTkEntry(frame, placeholder_text="Fecha nacimiento (YYYY-MM-DD)", **entry_cfg)
        self.reg_fecha.pack(pady=6)
        self.reg_correo  = ctk.CTkEntry(frame, placeholder_text="Correo Institucional", **entry_cfg)
        self.reg_correo.pack(pady=6)
        self.reg_pass    = ctk.CTkEntry(frame, placeholder_text="Contraseña", show="●", **entry_cfg)
        self.reg_pass.pack(pady=6)

        roles = self.auth.obtener_roles()
        self._roles_map = {r['nombre_rol']: r['idRolUsuario'] for r in roles}
        roles_names     = list(self._roles_map.keys()) or ["Sin roles disponibles"]

        self.reg_rol = ctk.CTkComboBox(
            frame, values=roles_names,
            width=320, height=40, font=("Roboto", 13),
            fg_color=COLOR_AZUL_MARINO,
            border_color=COLOR_ROJO,
            button_color=COLOR_ROJO,
            button_hover_color="#b71c1c"
        )
        self.reg_rol.pack(pady=6)

        self._btn_principal(frame, "FINALIZAR REGISTRO", self.ejecutar_registro)
        self._btn_secundario(frame, "← Volver al Login", self.mostrar_login)
        self._footer(frame)

    # ======================== CONTROLADORES ========================

    def ejecutar_login(self):
        usuario  = self.ent_id.get().strip()
        password = self.ent_pass.get()

        if not usuario or not password:
            messagebox.showwarning("Campos Vacíos", "Por favor completa todos los campos.")
            return

        resultado = self.auth.login(usuario, password)

        if resultado['success']:
            u = resultado['user']
            nombre = (f"{u.get('nombre','')} {u.get('apellido_paterno','')}".strip()
                      or u.get('nombre_usuario', usuario))
            messagebox.showinfo("✓ Acceso Concedido",
                                f"Bienvenido/a {nombre}\n\n"
                                f"Rol: {u.get('nombre_rol', 'N/A')}\n"
                                f"Usuario: {u.get('nombre_usuario', usuario)}")
            # → redirigir al dashboard
        elif resultado['bloqueado']:
            messagebox.showerror("🔒 Cuenta Bloqueada",
                                 "Tu cuenta ha sido bloqueada.\n\n"
                                 "Contacta al Subdirector General.")
        else:
            messagebox.showerror("✗ Error de Autenticación", resultado['message'])

    def ejecutar_registro(self):
        usuario  = self.reg_usuario.get().strip()
        nombre   = self.reg_nombre.get().strip()
        ap       = self.reg_ap.get().strip()
        am       = self.reg_am.get().strip()
        fecha    = self.reg_fecha.get().strip()
        correo   = self.reg_correo.get().strip()
        password = self.reg_pass.get()
        id_rol   = self._roles_map.get(self.reg_rol.get())

        if not all([usuario, nombre, ap, am, fecha, password, id_rol]):
            messagebox.showwarning("Campos Vacíos", "Completa todos los campos requeridos.")
            return
        if len(password) < 4:
            messagebox.showwarning("Contraseña Débil", "Mínimo 4 caracteres.")
            return

        resultado = self.auth.registrar_usuario(
            nombre_usuario=usuario, correo=correo, password=password,
            nombre=nombre, apellido_paterno=ap, apellido_materno=am,
            fecha_nacimiento=fecha, id_rol=id_rol
        )

        if resultado['success']:
            messagebox.showinfo(
                "✓ Registro Exitoso",
                f"Usuario creado correctamente.\n\n"
                f"🔑 TU TOKEN DE 4 DÍGITOS:\n{resultado['token']}\n\n"
                f"⚠ Guárdalo — lo necesitarás para\nrestablecer tu contraseña.")
            self.mostrar_login()
        else:
            messagebox.showerror("Error en Registro", resultado['message'])


if __name__ == "__main__":
    app = AppAndamios()
    app.mainloop()
