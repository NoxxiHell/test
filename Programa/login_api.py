import customtkinter as ctk
from tkinter import messagebox

# --- CONFIGURACIÓN DE COLORES CORPORATIVOS ANDAMIOS TORRES ---
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

COLOR_AZUL_MARINO = "#1a2b4a"
COLOR_ROJO = "#d32f2f"
COLOR_GRIS_CLARO = "#e0e0e0"
COLOR_BLANCO = "#ffffff"
COLOR_AZUL_ACENTO = "#2c3e50"
COLOR_AMARILLO = "#f9a825"
COLOR_VERDE = "#2e7d32"

from auth_api import AuthAPIClient


# ============================================================================
# UTILIDADES DE ANIMACIÓN
# ============================================================================
class Animaciones:
    @staticmethod
    def fade_in(ventana, duracion_ms=300, pasos=15, callback=None):
        """Efecto de aparición gradual (fade in) en la ventana."""
        alpha_step = 1.0 / pasos
        delay = duracion_ms // pasos

        def step(alpha):
            if alpha <= 1.0:
                ventana.attributes("-alpha", alpha)
                ventana.after(delay, step, round(alpha + alpha_step, 2))
            else:
                ventana.attributes("-alpha", 1.0)
                if callback:
                    callback()

        ventana.attributes("-alpha", 0.0)
        ventana.after(10, step, alpha_step)

    @staticmethod
    def fade_out(ventana, duracion_ms=200, pasos=10, callback=None):
        """Efecto de desvanecimiento (fade out) antes de cambiar de vista."""
        alpha_step = 1.0 / pasos
        delay = duracion_ms // pasos

        def step(alpha):
            if alpha >= 0.0:
                ventana.attributes("-alpha", alpha)
                ventana.after(delay, step, round(alpha - alpha_step, 2))
            else:
                ventana.attributes("-alpha", 0.0)
                if callback:
                    callback()

        ventana.after(10, step, 1.0 - alpha_step)

    @staticmethod
    def slide_in_frame(frame, ventana, direccion="derecha", duracion_ms=300, pasos=20):
        """Desliza un frame hacia adentro desde la dirección indicada."""
        ancho  = ventana.winfo_width()  or 500
        alto   = ventana.winfo_height() or 750
        delay  = duracion_ms // pasos

        if direccion == "derecha":
            inicio_x, inicio_y, fin_x, fin_y = ancho, 40, 40, 40
        elif direccion == "izquierda":
            inicio_x, inicio_y, fin_x, fin_y = -ancho, 40, 40, 40
        elif direccion == "abajo":
            inicio_x, inicio_y, fin_x, fin_y = 40, alto, 40, 40
        else:
            inicio_x, inicio_y, fin_x, fin_y = 40, -alto, 40, 40

        frame.place(x=inicio_x, y=inicio_y, relwidth=1, relheight=1)
        frame.lift()

        dx = (fin_x - inicio_x) / pasos
        dy = (fin_y - inicio_y) / pasos

        def step(paso, x, y):
            if paso <= pasos:
                frame.place(x=round(x), y=round(y), relwidth=1, relheight=1)
                ventana.after(delay, step, paso + 1, x + dx, y + dy)
            else:
                frame.place(x=fin_x, y=fin_y, relwidth=1, relheight=1)

        ventana.after(10, step, 1, inicio_x + dx, inicio_y + dy)

    @staticmethod
    def pulsar_boton(boton, color_original, color_pulso, veces=3, intervalo=120):
        """Hace pulsar un botón con color alternado para llamar la atención."""
        def toggle(n, usando_pulso):
            if n > 0:
                boton.configure(fg_color=color_pulso if usando_pulso else color_original)
                boton.after(intervalo, toggle, n - 1, not usando_pulso)
            else:
                boton.configure(fg_color=color_original)

        toggle(veces * 2, True)

    @staticmethod
    def shake_entry(entry, veces=4, distancia=8, intervalo=40):
        """Sacude un campo de entrada para indicar error."""
        x_orig = entry.winfo_x()
        y_orig = entry.winfo_y()

        def toggle(n, hacia_derecha):
            if n > 0:
                dx = distancia if hacia_derecha else -distancia
                entry.place(x=x_orig + dx, y=y_orig)
                entry.after(intervalo, toggle, n - 1, not hacia_derecha)
            else:
                entry.place(x=x_orig, y=y_orig)

        # Solo aplica shake si el widget usa place
        toggle(veces * 2, True)

    @staticmethod
    def animar_entrada_widgets(widgets, delay_base=80):
        """Hace aparecer una lista de widgets uno a uno con efecto de deslizamiento."""
        for i, widget in enumerate(widgets):
            widget.configure(fg_color=widget.cget("fg_color") if hasattr(widget, 'cget') else None)

            def aparecer(w=widget, d=i * delay_base):
                def _show():
                    try:
                        w.pack_configure()
                    except Exception:
                        pass
                w.after(d, _show)


# ============================================================================
# APLICACIÓN PRINCIPAL
# ============================================================================
class AppAndamios(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Andamios Torres - Sistema de Producción")
        self.geometry("500x750")
        self.configure(fg_color=COLOR_AZUL_MARINO)
        self.resizable(False, False)

        self.auth = AuthAPIClient()
        self._frame_actual = None

        # Fade in al abrir la app
        Animaciones.fade_in(self, duracion_ms=400)
        self.mostrar_login()

    def _cambiar_vista(self, construir_vista_fn, direccion="derecha"):
        """Transición animada entre vistas: fade out → construir → slide in."""
        def _hacer_transicion():
            if self._frame_actual:
                self._frame_actual.destroy()
            nuevo_frame = construir_vista_fn()
            self._frame_actual = nuevo_frame
            Animaciones.slide_in_frame(nuevo_frame, self, direccion=direccion)
            Animaciones.fade_in(self, duracion_ms=200)

        Animaciones.fade_out(self, duracion_ms=150, callback=_hacer_transicion)

    # ======================== NAVEGACIÓN ========================

    def mostrar_login(self, direccion="izquierda"):
        self._cambiar_vista(self._construir_login, direccion=direccion)

    def mostrar_registro(self):
        self._cambiar_vista(self._construir_registro, direccion="derecha")

    def mostrar_recuperar(self):
        self._cambiar_vista(self._construir_recuperar, direccion="derecha")

    # ======================== CONSTRUCTORES DE VISTA ========================

    def _construir_login(self):
        self.geometry("500x750")

        frame = ctk.CTkFrame(self, fg_color=COLOR_AZUL_ACENTO, corner_radius=20)

        header = ctk.CTkFrame(frame, fg_color="transparent")
        header.pack(pady=(30, 10))
        ctk.CTkLabel(header, text="⚙", font=("Arial", 60), text_color=COLOR_GRIS_CLARO).pack()
        ctk.CTkLabel(header, text="ANDAMIOS", font=("Roboto", 32, "bold"), text_color=COLOR_BLANCO).pack()
        ctk.CTkLabel(header, text="TORRES",   font=("Roboto", 32, "bold"), text_color=COLOR_ROJO).pack()
        ctk.CTkLabel(header, text="Sistema de Producción", font=("Roboto", 18), text_color=COLOR_GRIS_CLARO).pack(pady=(5, 0))

        ctk.CTkFrame(frame, height=2, fg_color=COLOR_ROJO).pack(fill="x", padx=50, pady=20)
        ctk.CTkLabel(frame, text="INICIAR SESIÓN", font=("Roboto", 18, "bold"), text_color=COLOR_BLANCO).pack(pady=(10, 20))

        self.ent_id   = ctk.CTkEntry(frame, placeholder_text="👤 Nombre de Usuario", width=320, height=45, font=("Roboto", 14), fg_color=COLOR_AZUL_MARINO, border_color=COLOR_ROJO, border_width=2)
        self.ent_pass = ctk.CTkEntry(frame, placeholder_text="🔒 Contraseña", show="●", width=320, height=45, font=("Roboto", 14), fg_color=COLOR_AZUL_MARINO, border_color=COLOR_ROJO, border_width=2)

        # Aparición escalonada de campos
        self.ent_id.pack(pady=10)
        self.ent_pass.pack(pady=10)

        ctk.CTkButton(frame, text="¿Olvidaste tu contraseña?", command=self.mostrar_recuperar, width=320, height=28, font=("Roboto", 12, "underline"), fg_color="transparent", hover_color=COLOR_AZUL_ACENTO, text_color=COLOR_AMARILLO, cursor="hand2").pack(pady=(0, 10))

        btn_entrar = ctk.CTkButton(frame, text="ENTRAR", command=self._anim_y_login, width=320, height=45, font=("Roboto", 16, "bold"), fg_color=COLOR_ROJO, hover_color="#b71c1c", corner_radius=10)
        btn_entrar.pack(pady=(10, 20))

        ctk.CTkButton(frame, text="Registrar Nuevo Usuario", command=self.mostrar_registro, width=320, height=40, font=("Roboto", 13), fg_color="transparent", border_width=2, border_color=COLOR_GRIS_CLARO, hover_color=COLOR_AZUL_MARINO, text_color=COLOR_GRIS_CLARO).pack(pady=10)
        ctk.CTkLabel(frame, text="© 2026 Andamios Torres S.A. de C.V.", font=("Roboto", 10), text_color=COLOR_GRIS_CLARO).pack(side="bottom", pady=20)

        return frame

    def _construir_registro(self):
        self.geometry("500x700")

        frame = ctk.CTkFrame(self, fg_color=COLOR_AZUL_ACENTO, corner_radius=20)

        ctk.CTkLabel(frame, text="⚙", font=("Arial", 50), text_color=COLOR_GRIS_CLARO).pack(pady=(20, 0))
        ctk.CTkLabel(frame, text="REGISTRO DE PERSONAL", font=("Roboto", 22, "bold"), text_color=COLOR_BLANCO).pack(pady=5)
        ctk.CTkFrame(frame, height=2, fg_color=COLOR_ROJO).pack(fill="x", padx=50, pady=15)

        self.reg_usuario      = ctk.CTkEntry(frame, placeholder_text="👤 Nombre de Usuario",   width=320, height=45, font=("Roboto", 13), fg_color=COLOR_AZUL_MARINO, border_color=COLOR_ROJO, border_width=2)
        self.reg_correo       = ctk.CTkEntry(frame, placeholder_text="✉ Correo Electrónico",   width=320, height=45, font=("Roboto", 13), fg_color=COLOR_AZUL_MARINO, border_color=COLOR_ROJO, border_width=2)
        self.reg_pass         = ctk.CTkEntry(frame, placeholder_text="🔒 Contraseña",           show="●", width=320, height=45, font=("Roboto", 13), fg_color=COLOR_AZUL_MARINO, border_color=COLOR_ROJO, border_width=2)
        self.reg_pass_confirm = ctk.CTkEntry(frame, placeholder_text="🔒 Confirmar Contraseña", show="●", width=320, height=45, font=("Roboto", 13), fg_color=COLOR_AZUL_MARINO, border_color=COLOR_ROJO, border_width=2)

        # Aparición escalonada
        for i, w in enumerate([self.reg_usuario, self.reg_correo, self.reg_pass, self.reg_pass_confirm]):
            w.pack_forget()
            frame.after(i * 100, lambda widget=w: widget.pack(pady=8))

        ctk.CTkButton(frame, text="REGISTRARSE", command=self._anim_y_registro, width=320, height=45, font=("Roboto", 15, "bold"), fg_color=COLOR_ROJO, hover_color="#b71c1c", corner_radius=10).pack(pady=20)
        ctk.CTkButton(frame, text="← Regresar", command=lambda: self.mostrar_login("izquierda"), width=320, height=40, font=("Roboto", 13), fg_color="transparent", border_width=2, border_color=COLOR_GRIS_CLARO, hover_color=COLOR_AZUL_MARINO, text_color=COLOR_GRIS_CLARO).pack()

        return frame

    def _construir_recuperar(self):
        self.geometry("500x750")

        self._rec_paso = 1
        self._rec_usuario_guardado = None

        frame = ctk.CTkFrame(self, fg_color=COLOR_AZUL_ACENTO, corner_radius=20)

        header = ctk.CTkFrame(frame, fg_color="transparent")
        header.pack(pady=(20, 5))
        self._lbl_icono_rec = ctk.CTkLabel(header, text="🔑", font=("Arial", 50))
        self._lbl_icono_rec.pack()
        self._lbl_titulo_rec = ctk.CTkLabel(header, text="RECUPERAR CONTRASEÑA", font=("Roboto", 20, "bold"), text_color=COLOR_BLANCO)
        self._lbl_titulo_rec.pack(pady=(5, 0))

        ctk.CTkFrame(frame, height=2, fg_color=COLOR_ROJO).pack(fill="x", padx=50, pady=10)

        self._lbl_instruccion = ctk.CTkLabel(frame, text="", font=("Roboto", 13), text_color=COLOR_GRIS_CLARO, justify="center")
        self._lbl_instruccion.pack(pady=(0, 5))

        self._form_rec = ctk.CTkFrame(frame, fg_color="transparent")
        self._form_rec.pack(fill="x", pady=10)

        self._btn_rec_accion = ctk.CTkButton(frame, text="", command=self._procesar_recuperacion, width=320, height=45, font=("Roboto", 15, "bold"), corner_radius=10)
        self._btn_rec_accion.pack(pady=20)

        ctk.CTkButton(frame, text="← Regresar al Login", command=lambda: self.mostrar_login("izquierda"), width=320, height=40, font=("Roboto", 13), fg_color="transparent", border_width=2, border_color=COLOR_GRIS_CLARO, hover_color=COLOR_AZUL_MARINO, text_color=COLOR_GRIS_CLARO).pack()

        self._frame_recuperar = frame
        self._cargar_paso_recuperar(1)
        return frame

    # ======================== PASOS DE RECUPERACIÓN ========================

    PASOS_CFG = {
        1: {"icono": "🔑", "titulo": "RECUPERAR CONTRASEÑA",  "inst": "Ingresa tu usuario y correo\npara recibir el token por email.", "btn": "ENVIAR TOKEN AL CORREO", "color": COLOR_ROJO,     "hover": "#b71c1c", "txt": COLOR_BLANCO},
        2: {"icono": "📧", "titulo": "VERIFICAR TOKEN",        "inst": "Revisa tu correo e ingresa\nel token de 4 dígitos.",           "btn": "VERIFICAR TOKEN",        "color": COLOR_AMARILLO, "hover": "#f57f17", "txt": "#000000"},
        3: {"icono": "✅", "titulo": "NUEVA CONTRASEÑA",       "inst": "Token verificado.\nCrea tu nueva contraseña.",                 "btn": "GUARDAR CONTRASEÑA",     "color": COLOR_VERDE,    "hover": "#1b5e20", "txt": COLOR_BLANCO},
    }

    def _cargar_paso_recuperar(self, paso: int):
        cfg = self.PASOS_CFG[paso]
        self._rec_paso = paso

        self._lbl_icono_rec.configure(text=cfg["icono"])
        self._lbl_titulo_rec.configure(text=cfg["titulo"])
        self._lbl_instruccion.configure(text=cfg["inst"])
        self._btn_rec_accion.configure(text=cfg["btn"], fg_color=cfg["color"], hover_color=cfg["hover"], text_color=cfg["txt"])

        for w in self._form_rec.winfo_children():
            w.destroy()

        nuevos = []
        if paso == 1:
            self._rec_usuario = ctk.CTkEntry(self._form_rec, placeholder_text="👤 Nombre de Usuario", width=320, height=45, font=("Roboto", 13), fg_color=COLOR_AZUL_MARINO, border_color=COLOR_ROJO, border_width=2)
            self._rec_correo  = ctk.CTkEntry(self._form_rec, placeholder_text="✉ Correo Electrónico",  width=320, height=45, font=("Roboto", 13), fg_color=COLOR_AZUL_MARINO, border_color=COLOR_ROJO, border_width=2)
            nuevos = [self._rec_usuario, self._rec_correo]

        elif paso == 2:
            self._rec_token = ctk.CTkEntry(self._form_rec, placeholder_text="🔑 Token (4 dígitos)", width=320, height=45, font=("Roboto", 13), fg_color=COLOR_AZUL_MARINO, border_color=COLOR_AMARILLO, border_width=2)
            nuevos = [self._rec_token]

        elif paso == 3:
            self._rec_nueva_pass    = ctk.CTkEntry(self._form_rec, placeholder_text="🔒 Nueva Contraseña",    show="●", width=320, height=45, font=("Roboto", 13), fg_color=COLOR_AZUL_MARINO, border_color=COLOR_VERDE, border_width=2)
            self._rec_confirma_pass = ctk.CTkEntry(self._form_rec, placeholder_text="🔒 Confirmar Contraseña", show="●", width=320, height=45, font=("Roboto", 13), fg_color=COLOR_AZUL_MARINO, border_color=COLOR_VERDE, border_width=2)
            nuevos = [self._rec_nueva_pass, self._rec_confirma_pass]

        # Aparición escalonada de los campos del paso
        for i, w in enumerate(nuevos):
            w.pack_forget()
            self._form_rec.after(i * 120, lambda widget=w: widget.pack(pady=8))

        # Pulsar el botón para llamar la atención
        Animaciones.pulsar_boton(self._btn_rec_accion, cfg["color"], "#888888", veces=2)

    # ======================== ANIMACIONES EN BOTONES ========================

    def _anim_y_login(self):
        """Animación en botón ENTRAR antes de procesar."""
        Animaciones.pulsar_boton(self._frame_actual.winfo_children()[-2] if self._frame_actual else self, COLOR_ROJO, "#b71c1c", veces=1, intervalo=80)
        self.after(160, self.ejecutar_login)

    def _anim_y_registro(self):
        Animaciones.pulsar_boton(self._frame_actual.winfo_children()[-2] if self._frame_actual else self, COLOR_ROJO, "#b71c1c", veces=1, intervalo=80)
        self.after(160, self.ejecutar_registro)

    # ======================== CONTROLADORES ========================

    def ejecutar_login(self):
        nombre_usuario = self.ent_id.get().strip()
        password = self.ent_pass.get()

        if not nombre_usuario or not password:
            messagebox.showwarning("Campos Vacíos", "Por favor completa todos los campos")
            return

        resultado = self.auth.login(nombre_usuario, password)

        if resultado.get('status') == 'success':
            self.auth.token_jwt = resultado.get('token')
            messagebox.showinfo("✓ Acceso Concedido", f"Bienvenido/a {nombre_usuario}\n\nID de Usuario: {resultado.get('user_id', 'N/A')}")
            # TODO: self.mostrar_menu_principal()
        else:
            msg = resultado.get('message') or resultado.get('detail') or str(resultado)
            messagebox.showerror("✗ Error de Autenticación", msg)

    def ejecutar_registro(self):
        nombre_usuario  = self.reg_usuario.get().strip()
        correo          = self.reg_correo.get().strip()
        password        = self.reg_pass.get()
        password_confirm= self.reg_pass_confirm.get()

        if not all([nombre_usuario, password, password_confirm]):
            messagebox.showwarning("Campos Vacíos", "Nombre de usuario y contraseñas son obligatorios")
            return
        if password != password_confirm:
            messagebox.showwarning("Contraseñas no coinciden", "Las contraseñas no son iguales")
            return
        if len(password) < 4:
            messagebox.showwarning("Contraseña Débil", "Mínimo 4 caracteres")
            return

        resultado = self.auth.registrar_usuario(nombre_usuario, correo, password)

        if resultado.get('status') == 'success' or resultado.get('success'):
            messagebox.showinfo("✓ Registro Exitoso",
                f"Usuario creado.\n\n🔑 TOKEN: {resultado.get('token', 'N/A')}\n\n⚠ Guárdalo.")
            self.mostrar_login("izquierda")
        else:
            msg = resultado.get('message') or resultado.get('detail') or str(resultado)
            messagebox.showerror("Error en Registro", msg)

    def _procesar_recuperacion(self):
        if self._rec_paso == 1:
            usuario = self._rec_usuario.get().strip()
            correo  = self._rec_correo.get().strip()
            if not usuario or not correo:
                messagebox.showwarning("Campos Vacíos", "Completa usuario y correo.")
                return
            resultado = self.auth.pedir_token(correo)
            if resultado.get('status') == 'success' or resultado.get('success'):
                self._rec_usuario_guardado = usuario
                self._cargar_paso_recuperar(2)
                messagebox.showinfo("📧 Token Enviado", "Revisa tu correo e ingresa el token.")
            else:
                msg = resultado.get('message') or resultado.get('detail') or str(resultado)
                messagebox.showerror("Error", msg)

        elif self._rec_paso == 2:
            token_str = self._rec_token.get().strip()
            if not token_str:
                messagebox.showwarning("Campo Vacío", "Ingresa el token.")
                return
            try:
                token_int = int(token_str)
            except ValueError:
                messagebox.showerror("Token Inválido", "Solo números.")
                return
            resultado = self.auth.verificar_token(token_int)
            if resultado.get('status') == 'success' or resultado.get('success'):
                self._cargar_paso_recuperar(3)
            else:
                msg = resultado.get('message') or resultado.get('detail') or str(resultado)
                messagebox.showerror("Token Incorrecto", msg)

        elif self._rec_paso == 3:
            nueva_pass    = self._rec_nueva_pass.get()
            confirma_pass = self._rec_confirma_pass.get()
            if not nueva_pass or not confirma_pass:
                messagebox.showwarning("Campos Vacíos", "Completa ambas contraseñas.")
                return
            if nueva_pass != confirma_pass:
                messagebox.showerror("No Coinciden", "Las contraseñas no coinciden.")
                return
            if len(nueva_pass) < 4:
                messagebox.showwarning("Contraseña Débil", "Mínimo 4 caracteres.")
                return
            resultado = self.auth.cambiar_contrasena(self._rec_usuario_guardado, nueva_pass)
            if resultado.get('status') == 'success' or resultado.get('success'):
                messagebox.showinfo("✅ Éxito", "Contraseña actualizada.\nYa puedes iniciar sesión.")
                self.mostrar_login("izquierda")
            else:
                msg = resultado.get('message') or resultado.get('detail') or str(resultado)
                messagebox.showerror("Error", msg)


if __name__ == "__main__":
    app = AppAndamios()
    app.mainloop()