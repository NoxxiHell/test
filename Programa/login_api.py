import customtkinter as ctk
import threading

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
# NOTIFICACIONES ANIMADAS — centradas DENTRO de la ventana padre
# ============================================================================
_TIPOS = {
    "info":    ("ℹ",  "#1565c0", "#1976d2"),
    "success": ("✓",  "#2e7d32", "#43a047"),
    "warning": ("!",  "#e65100", "#fb8c00"),
    "error":   ("✗",  "#c62828", "#e53935"),
}

class Notificacion(ctk.CTkToplevel):
    def __init__(self, parent, tipo, titulo, mensaje, callback=None):
        super().__init__(parent)
        self._callback = callback
        self._parent = parent

        self.overrideredirect(True)
        self.attributes("-topmost", True)
        self.attributes("-alpha", 0.0)
        self.configure(fg_color="#1c2833")

        icono, c_borde, c_btn = _TIPOS.get(tipo, _TIPOS["info"])

        # Borde de color
        borde = ctk.CTkFrame(self, fg_color=c_borde, corner_radius=16)
        borde.pack(fill="both", expand=True)

        inner = ctk.CTkFrame(borde, fg_color="#1c2833", corner_radius=13)
        inner.pack(fill="both", expand=True, padx=3, pady=3)

        # Círculo con ícono
        circulo = ctk.CTkFrame(inner, fg_color=c_btn, corner_radius=35, width=70, height=70)
        circulo.pack(pady=(24, 10))
        circulo.pack_propagate(False)
        ctk.CTkLabel(circulo, text=icono, font=("Arial", 30, "bold"), text_color=COLOR_BLANCO).place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(inner, text=titulo, font=("Roboto", 15, "bold"), text_color=COLOR_BLANCO).pack(pady=(2, 6))
        ctk.CTkFrame(inner, height=1, fg_color=c_borde).pack(fill="x", padx=28, pady=2)
        ctk.CTkLabel(inner, text=mensaje, font=("Roboto", 12), text_color=COLOR_GRIS_CLARO, wraplength=270, justify="center").pack(pady=(8, 16), padx=20)

        ctk.CTkButton(inner, text="  Aceptar  ", command=self._cerrar, height=40,
                      font=("Roboto", 13, "bold"), fg_color=c_btn, hover_color=c_borde,
                      corner_radius=10, width=160).pack(pady=(0, 24))

        # ── Posición: DENTRO de la ventana padre ──────────────────────────────
        self.update_idletasks()
        w = 340
        h = self.winfo_reqheight()

        # Forzar que la geometría del padre esté actualizada
        parent.update_idletasks()
        px = parent.winfo_rootx()
        py = parent.winfo_rooty()
        pw = parent.winfo_width()
        ph = parent.winfo_height()

        # Centrar dentro del padre, con límites para no salirse
        x = px + (pw - w) // 2
        y = py + (ph - h) // 2

        # Asegurarse que no salga de la pantalla
        screen_w = parent.winfo_screenwidth()
        screen_h = parent.winfo_screenheight()
        x = max(px, min(x, px + pw - w))
        y = max(py, min(y, py + ph - h))
        x = max(0, min(x, screen_w - w))
        y = max(0, min(y, screen_h - h))

        self.geometry(f"{w}x{h}+{x}+{y}")

        # Deshabilitar clic fuera (modal)
        self.grab_set()

        # Fade in
        self._fade(0.0, 1.0, pasos=14, delay=18)

    def _fade(self, desde, hasta, pasos, delay):
        step = (hasta - desde) / pasos
        def tick(a, n):
            try:
                self.attributes("-alpha", max(0.0, min(1.0, a)))
                if n > 0:
                    self.after(delay, tick, a + step, n - 1)
            except Exception:
                pass
        tick(desde + step, pasos - 1)

    def _cerrar(self):
        self._fade(1.0, 0.0, pasos=10, delay=15)
        self.after(180, self._destruir)

    def _destruir(self):
        try:
            self.grab_release()
            self.destroy()
        except Exception:
            pass
        if self._callback:
            self._callback()


def notificar(parent, tipo, titulo, mensaje, callback=None):
    Notificacion(parent, tipo, titulo, mensaje, callback)


# ============================================================================
# SPINNER DE CARGA — overlay sobre el frame actual
# ============================================================================
class SpinnerCarga(ctk.CTkFrame):
    """Overlay con spinner animado que bloquea la UI mientras carga."""
    _FRAMES = ["◐", "◓", "◑", "◒"]

    def __init__(self, parent, mensaje="Verificando..."):
        super().__init__(parent, fg_color="#1a2b4a", corner_radius=0)
        self.place(x=0, y=0, relwidth=1, relheight=1)
        self.lift()

        # Caja centrada
        caja = ctk.CTkFrame(self, fg_color=COLOR_AZUL_ACENTO, corner_radius=16, width=200, height=130)
        caja.place(relx=0.5, rely=0.5, anchor="center")
        caja.pack_propagate(False)

        self._lbl_spinner = ctk.CTkLabel(caja, text="◐", font=("Arial", 40), text_color=COLOR_ROJO)
        self._lbl_spinner.pack(pady=(22, 6))

        ctk.CTkLabel(caja, text=mensaje, font=("Roboto", 13), text_color=COLOR_GRIS_CLARO).pack()

        self._frame_idx = 0
        self._activo = True
        self._animar()

    def _animar(self):
        if self._activo:
            self._lbl_spinner.configure(text=self._FRAMES[self._frame_idx % len(self._FRAMES)])
            self._frame_idx += 1
            self.after(120, self._animar)

    def destruir(self):
        self._activo = False
        self.destroy()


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
        self.mostrar_login()

    def limpiar_ventana(self):
        for widget in self.winfo_children():
            widget.destroy()

    # ======================== VISTA LOGIN ========================

    def mostrar_login(self):
        self.limpiar_ventana()
        self.geometry("500x750")

        frame_login = ctk.CTkFrame(self, fg_color=COLOR_AZUL_ACENTO, corner_radius=20)
        frame_login.pack(pady=40, padx=40, fill="both", expand=True)

        header_frame = ctk.CTkFrame(frame_login, fg_color="transparent")
        header_frame.pack(pady=(30, 10))

        ctk.CTkLabel(header_frame, text="⚙", font=("Arial", 60), text_color=COLOR_GRIS_CLARO).pack()
        ctk.CTkLabel(header_frame, text="ANDAMIOS", font=("Roboto", 32, "bold"), text_color=COLOR_BLANCO).pack()
        ctk.CTkLabel(header_frame, text="TORRES", font=("Roboto", 32, "bold"), text_color=COLOR_ROJO).pack()
        ctk.CTkLabel(header_frame, text="Sistema de Producción", font=("Roboto", 18), text_color=COLOR_GRIS_CLARO).pack(pady=(5, 0))

        ctk.CTkFrame(frame_login, height=2, fg_color=COLOR_ROJO).pack(fill="x", padx=50, pady=20)
        ctk.CTkLabel(frame_login, text="INICIAR SESIÓN", font=("Roboto", 18, "bold"), text_color=COLOR_BLANCO).pack(pady=(10, 20))

        self.ent_id = ctk.CTkEntry(frame_login, placeholder_text="👤 Nombre de Usuario", width=320, height=45, font=("Roboto", 14), fg_color=COLOR_AZUL_MARINO, border_color=COLOR_ROJO, border_width=2)
        self.ent_id.pack(pady=10)

        self.ent_pass = ctk.CTkEntry(frame_login, placeholder_text="🔒 Contraseña", show="●", width=320, height=45, font=("Roboto", 14), fg_color=COLOR_AZUL_MARINO, border_color=COLOR_ROJO, border_width=2)
        self.ent_pass.pack(pady=10)

        ctk.CTkButton(frame_login, text="¿Olvidaste tu contraseña?", command=self.mostrar_recuperar, width=320, height=28, font=("Roboto", 12, "underline"), fg_color="transparent", hover_color=COLOR_AZUL_ACENTO, text_color=COLOR_AMARILLO, cursor="hand2").pack(pady=(0, 10))

        self._btn_entrar = ctk.CTkButton(frame_login, text="ENTRAR", command=self.ejecutar_login, width=320, height=45, font=("Roboto", 16, "bold"), fg_color=COLOR_ROJO, hover_color="#b71c1c", corner_radius=10)
        self._btn_entrar.pack(pady=(10, 20))

        ctk.CTkButton(frame_login, text="Registrar Nuevo Usuario", command=self.mostrar_registro, width=320, height=40, font=("Roboto", 13), fg_color="transparent", border_width=2, border_color=COLOR_GRIS_CLARO, hover_color=COLOR_AZUL_MARINO, text_color=COLOR_GRIS_CLARO).pack(pady=10)
        ctk.CTkLabel(frame_login, text="© 2026 Andamios Torres S.A. de C.V.", font=("Roboto", 10), text_color=COLOR_GRIS_CLARO).pack(side="bottom", pady=20)

        self._frame_login = frame_login

    # ======================== VISTA REGISTRO ========================

    def mostrar_registro(self):
        self.limpiar_ventana()
        self.geometry("500x700")

        frame_registro = ctk.CTkFrame(self, fg_color=COLOR_AZUL_ACENTO, corner_radius=20)
        frame_registro.pack(pady=30, padx=40, fill="both", expand=True)

        ctk.CTkLabel(frame_registro, text="⚙", font=("Arial", 50), text_color=COLOR_GRIS_CLARO).pack(pady=(20, 0))
        ctk.CTkLabel(frame_registro, text="REGISTRO DE PERSONAL", font=("Roboto", 22, "bold"), text_color=COLOR_BLANCO).pack(pady=5)
        ctk.CTkFrame(frame_registro, height=2, fg_color=COLOR_ROJO).pack(fill="x", padx=50, pady=15)

        self.reg_usuario = ctk.CTkEntry(frame_registro, placeholder_text="👤 Nombre de Usuario", width=320, height=45, font=("Roboto", 13), fg_color=COLOR_AZUL_MARINO, border_color=COLOR_ROJO, border_width=2)
        self.reg_usuario.pack(pady=8)
        self.reg_correo = ctk.CTkEntry(frame_registro, placeholder_text="✉ Correo Electrónico", width=320, height=45, font=("Roboto", 13), fg_color=COLOR_AZUL_MARINO, border_color=COLOR_ROJO, border_width=2)
        self.reg_correo.pack(pady=8)
        self.reg_pass = ctk.CTkEntry(frame_registro, placeholder_text="🔒 Contraseña", show="●", width=320, height=45, font=("Roboto", 13), fg_color=COLOR_AZUL_MARINO, border_color=COLOR_ROJO, border_width=2)
        self.reg_pass.pack(pady=8)
        self.reg_pass_confirm = ctk.CTkEntry(frame_registro, placeholder_text="🔒 Confirmar Contraseña", show="●", width=320, height=45, font=("Roboto", 13), fg_color=COLOR_AZUL_MARINO, border_color=COLOR_ROJO, border_width=2)
        self.reg_pass_confirm.pack(pady=8)

        ctk.CTkButton(frame_registro, text="REGISTRARSE", command=self.ejecutar_registro, width=320, height=45, font=("Roboto", 15, "bold"), fg_color=COLOR_ROJO, hover_color="#b71c1c", corner_radius=10).pack(pady=20)
        ctk.CTkButton(frame_registro, text="← Regresar", command=self.mostrar_login, width=320, height=40, font=("Roboto", 13), fg_color="transparent", border_width=2, border_color=COLOR_GRIS_CLARO, hover_color=COLOR_AZUL_MARINO, text_color=COLOR_GRIS_CLARO).pack()

    # ======================== VISTA RECUPERACIÓN (3 PASOS) ========================

    def mostrar_recuperar(self):
        self.limpiar_ventana()
        self.geometry("500x750")

        self._rec_paso = 1
        self._rec_usuario_guardado = None
        self._rec_user_id = None

        self._frame_rec = ctk.CTkFrame(self, fg_color=COLOR_AZUL_ACENTO, corner_radius=20)
        self._frame_rec.pack(pady=30, padx=40, fill="both", expand=True)

        header_frame = ctk.CTkFrame(self._frame_rec, fg_color="transparent")
        header_frame.pack(pady=(20, 5))

        self._lbl_icono_rec = ctk.CTkLabel(header_frame, text="🔑", font=("Arial", 50))
        self._lbl_icono_rec.pack()
        self._lbl_titulo_rec = ctk.CTkLabel(header_frame, text="RECUPERAR CONTRASEÑA", font=("Roboto", 20, "bold"), text_color=COLOR_BLANCO)
        self._lbl_titulo_rec.pack(pady=(5, 0))

        ctk.CTkFrame(self._frame_rec, height=2, fg_color=COLOR_ROJO).pack(fill="x", padx=50, pady=10)

        self._lbl_instruccion = ctk.CTkLabel(self._frame_rec, text="Ingresa tu usuario y correo\npara recibir el token por email.", font=("Roboto", 13), text_color=COLOR_GRIS_CLARO, justify="center")
        self._lbl_instruccion.pack(pady=(0, 5))

        self._form_rec = ctk.CTkFrame(self._frame_rec, fg_color="transparent")
        self._form_rec.pack(fill="x", pady=10)

        self._btn_rec_accion = ctk.CTkButton(self._frame_rec, text="ENVIAR TOKEN AL CORREO", command=self._procesar_recuperacion, width=320, height=45, font=("Roboto", 15, "bold"), fg_color=COLOR_ROJO, hover_color="#b71c1c", corner_radius=10)
        self._btn_rec_accion.pack(pady=20)

        ctk.CTkButton(self._frame_rec, text="← Regresar al Login", command=self.mostrar_login, width=320, height=40, font=("Roboto", 13), fg_color="transparent", border_width=2, border_color=COLOR_GRIS_CLARO, hover_color=COLOR_AZUL_MARINO, text_color=COLOR_GRIS_CLARO).pack()

        self._cargar_paso1()

    def _cargar_paso1(self):
        for w in self._form_rec.winfo_children(): w.destroy()
        self._lbl_icono_rec.configure(text="🔑")
        self._lbl_titulo_rec.configure(text="RECUPERAR CONTRASEÑA")
        self._lbl_instruccion.configure(text="Ingresa tu usuario y correo\npara recibir el token por email.")
        self._btn_rec_accion.configure(text="ENVIAR TOKEN AL CORREO", fg_color=COLOR_ROJO, hover_color="#b71c1c", text_color=COLOR_BLANCO)
        self._rec_usuario = ctk.CTkEntry(self._form_rec, placeholder_text="👤 Nombre de Usuario", width=320, height=45, font=("Roboto", 13), fg_color=COLOR_AZUL_MARINO, border_color=COLOR_ROJO, border_width=2)
        self._rec_usuario.pack(pady=8)
        self._rec_correo = ctk.CTkEntry(self._form_rec, placeholder_text="✉ Correo Electrónico", width=320, height=45, font=("Roboto", 13), fg_color=COLOR_AZUL_MARINO, border_color=COLOR_ROJO, border_width=2)
        self._rec_correo.pack(pady=8)

    def _cargar_paso2(self):
        for w in self._form_rec.winfo_children(): w.destroy()
        self._lbl_icono_rec.configure(text="📧")
        self._lbl_titulo_rec.configure(text="VERIFICAR TOKEN")
        self._lbl_instruccion.configure(text="Revisa tu correo e ingresa\nel token de 4 dígitos que recibiste.")
        self._btn_rec_accion.configure(text="VERIFICAR TOKEN", fg_color=COLOR_AMARILLO, hover_color="#f57f17", text_color="#000000")
        self._rec_token = ctk.CTkEntry(self._form_rec, placeholder_text="🔑 Token (4 dígitos)", width=320, height=45, font=("Roboto", 13), fg_color=COLOR_AZUL_MARINO, border_color=COLOR_AMARILLO, border_width=2)
        self._rec_token.pack(pady=8)

    def _cargar_paso3(self):
        for w in self._form_rec.winfo_children(): w.destroy()
        self._lbl_icono_rec.configure(text="✅")
        self._lbl_titulo_rec.configure(text="NUEVA CONTRASEÑA")
        self._lbl_instruccion.configure(text="Token verificado correctamente.\nAhora crea tu nueva contraseña.")
        self._btn_rec_accion.configure(text="GUARDAR CONTRASEÑA", fg_color=COLOR_VERDE, hover_color="#1b5e20", text_color=COLOR_BLANCO)
        self._rec_nueva_pass = ctk.CTkEntry(self._form_rec, placeholder_text="🔒 Nueva Contraseña", show="●", width=320, height=45, font=("Roboto", 13), fg_color=COLOR_AZUL_MARINO, border_color=COLOR_VERDE, border_width=2)
        self._rec_nueva_pass.pack(pady=8)
        self._rec_confirma_pass = ctk.CTkEntry(self._form_rec, placeholder_text="🔒 Confirmar Contraseña", show="●", width=320, height=45, font=("Roboto", 13), fg_color=COLOR_AZUL_MARINO, border_color=COLOR_VERDE, border_width=2)
        self._rec_confirma_pass.pack(pady=8)

    # ======================== CONTROLADORES ========================

    def ejecutar_login(self):
        nombre_usuario = self.ent_id.get().strip()
        password = self.ent_pass.get()

        if not nombre_usuario or not password:
            notificar(self, "warning", "Campos Vacíos", "Por favor completa\ntodos los campos.")
            return

        # ── Mostrar spinner y deshabilitar botón ──
        self._btn_entrar.configure(state="disabled", text="Verificando...")
        spinner = SpinnerCarga(self._frame_login, "Iniciando sesión...")

        def _llamar_api():
            resultado = self.auth.login(nombre_usuario, password)
            # Regresar al hilo principal para actualizar la UI
            self.after(0, lambda: _mostrar_resultado(resultado))

        def _mostrar_resultado(resultado):
            spinner.destruir()
            self._btn_entrar.configure(state="normal", text="ENTRAR")

            if resultado.get('status') == 'success':
                self.auth.token_jwt = resultado.get('token')
                notificar(self, "success", "Acceso Concedido",
                          f"Bienvenido/a {nombre_usuario}\nID de Usuario: {resultado.get('user_id', 'N/A')}")
                # TODO: callback=self.mostrar_menu_principal
            else:
                msg = resultado.get('message') or resultado.get('detail') or resultado.get('error') or str(resultado)
                notificar(self, "error", "Error de Autenticación", msg)

        # Llamar la API en un hilo separado para no congelar la UI
        threading.Thread(target=_llamar_api, daemon=True).start()

    def ejecutar_registro(self):
        nombre_usuario = self.reg_usuario.get().strip()
        correo = self.reg_correo.get().strip()
        password = self.reg_pass.get()
        password_confirm = self.reg_pass_confirm.get()

        if not all([nombre_usuario, password, password_confirm]):
            notificar(self, "warning", "Campos Vacíos", "Usuario y contraseñas son obligatorios.")
            return
        if password != password_confirm:
            notificar(self, "warning", "No Coinciden", "Las contraseñas ingresadas\nno son iguales.")
            return
        if len(password) < 4:
            notificar(self, "warning", "Contraseña Débil", "Mínimo 4 caracteres.")
            return

        resultado = self.auth.registrar_usuario(nombre_usuario, correo, password)

        if resultado.get('status') == 'success' or resultado.get('success'):
            notificar(self, "success", "Registro Exitoso",
                      f"Usuario creado correctamente.\n🔑 Token: {resultado.get('token', 'N/A')}\n⚠ Guárdalo.",
                      callback=self.mostrar_login)
        else:
            msg = resultado.get('message') or resultado.get('detail') or str(resultado)
            notificar(self, "error", "Error en Registro", msg)

    def _procesar_recuperacion(self):
        if self._rec_paso == 1:
            usuario = self._rec_usuario.get().strip()
            correo  = self._rec_correo.get().strip()
            if not usuario or not correo:
                notificar(self, "warning", "Campos Vacíos", "Completa el usuario y el correo.")
                return
            resultado = self.auth.pedir_token(correo)
            if resultado.get('status') == 'success' or resultado.get('success'):
                self._rec_usuario_guardado = usuario
                self._rec_paso = 2
                self._cargar_paso2()
                notificar(self, "info", "Token Enviado", "Se envió un token de 4 dígitos\na tu correo. Revísalo e ingrésalo.")
            else:
                msg = resultado.get('message') or resultado.get('detail') or str(resultado)
                notificar(self, "error", "Error", msg)

        elif self._rec_paso == 2:
            token_str = self._rec_token.get().strip()
            if not token_str:
                notificar(self, "warning", "Campo Vacío", "Por favor ingresa el token.")
                return
            try:
                token_int = int(token_str)
            except ValueError:
                notificar(self, "error", "Token Inválido", "El token debe contener\nsolo números.")
                return
            resultado = self.auth.verificar_token(token_int)
            if resultado.get('status') == 'success' or resultado.get('success'):
                # Guardar el user_id que devuelve la API
                self._rec_user_id = resultado.get('user_id')
                self._rec_paso = 3
                self._cargar_paso3()
            else:
                msg = resultado.get('message') or resultado.get('detail') or str(resultado)
                notificar(self, "error", "Token Incorrecto", msg)

        elif self._rec_paso == 3:
            nueva_pass    = self._rec_nueva_pass.get()
            confirma_pass = self._rec_confirma_pass.get()
            if not nueva_pass or not confirma_pass:
                notificar(self, "warning", "Campos Vacíos", "Completa ambas contraseñas.")
                return
            if nueva_pass != confirma_pass:
                notificar(self, "error", "No Coinciden", "Las contraseñas no coinciden.")
                return
            if len(nueva_pass) < 4:
                notificar(self, "warning", "Contraseña Débil", "Mínimo 4 caracteres.")
                return
            resultado = self.auth.cambiar_contrasena(self._rec_user_id, self._rec_usuario_guardado, nueva_pass)
            if resultado.get('status') == 'success' or resultado.get('success'):
                notificar(self, "success", "Éxito",
                          "Contraseña actualizada correctamente.\nYa puedes iniciar sesión.",
                          callback=self.mostrar_login)
            else:
                msg = resultado.get('message') or resultado.get('detail') or str(resultado)
                notificar(self, "error", "Error", msg)


if __name__ == "__main__":
    app = AppAndamios()
    app.mainloop()