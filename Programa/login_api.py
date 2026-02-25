import customtkinter as ctk

# --- COLORES CORPORATIVOS ---
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

COLOR_AZUL_MARINO = "#1a2b4a"
COLOR_ROJO        = "#d32f2f"
COLOR_GRIS_CLARO  = "#e0e0e0"
COLOR_BLANCO      = "#ffffff"
COLOR_AZUL_ACENTO = "#2c3e50"
COLOR_AMARILLO    = "#f9a825"
COLOR_VERDE       = "#2e7d32"

from auth_api import AuthAPIClient


# ============================================================================
# NOTIFICACIÓN ANIMADA PERSONALIZADA  (reemplaza messagebox)
# ============================================================================
ICONOS_TIPO = {
    "info":    ("ℹ",  "#1565c0", "#1e88e5"),
    "success": ("✓",  COLOR_VERDE, "#43a047"),
    "warning": ("!",  "#e65100", "#fb8c00"),
    "error":   ("✗",  COLOR_ROJO,  "#e53935"),
}

class Notificacion(ctk.CTkToplevel):
    def __init__(self, parent, tipo, titulo, mensaje, callback=None):
        super().__init__(parent)
        self.callback = callback
        self.overrideredirect(True)
        self.attributes("-topmost", True)
        self.configure(fg_color=COLOR_AZUL_ACENTO)
        self.attributes("-alpha", 0.0)

        icono, color_borde, color_btn = ICONOS_TIPO.get(tipo, ICONOS_TIPO["info"])

        borde = ctk.CTkFrame(self, fg_color=color_borde, corner_radius=14)
        borde.pack(fill="both", expand=True)

        interior = ctk.CTkFrame(borde, fg_color=COLOR_AZUL_ACENTO, corner_radius=11)
        interior.pack(padx=3, pady=3, fill="both", expand=True)

        # Círculo con icono
        circulo = ctk.CTkFrame(interior, fg_color=color_btn, corner_radius=30, width=60, height=60)
        circulo.pack(pady=(22, 8))
        circulo.pack_propagate(False)
        ctk.CTkLabel(circulo, text=icono, font=("Arial", 26, "bold"), text_color=COLOR_BLANCO).place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(interior, text=titulo, font=("Roboto", 15, "bold"), text_color=COLOR_BLANCO).pack(pady=(0, 4))
        ctk.CTkFrame(interior, height=1, fg_color=color_borde).pack(fill="x", padx=30, pady=4)
        ctk.CTkLabel(interior, text=mensaje, font=("Roboto", 12), text_color=COLOR_GRIS_CLARO, wraplength=270, justify="center").pack(pady=(4, 14), padx=20)

        ctk.CTkButton(interior, text="Aceptar", command=self._cerrar, width=160, height=38,
                      font=("Roboto", 13, "bold"), fg_color=color_btn,
                      hover_color=color_borde, corner_radius=10).pack(pady=(0, 22))

        self.update_idletasks()
        pw = parent.winfo_width();  ph = parent.winfo_height()
        px = parent.winfo_rootx();  py = parent.winfo_rooty()
        w  = 340;                   h  = self.winfo_reqheight()
        self.geometry(f"{w}x{h}+{px + (pw-w)//2}+{py + (ph-h)//2}")

        self._animar(0.0, 1.0, 15, 16)

    def _animar(self, desde, hasta, pasos, delay):
        step = (hasta - desde) / pasos
        def tick(a, n):
            self.attributes("-alpha", max(0.0, min(1.0, a)))
            if n > 0:
                self.after(delay, tick, a + step, n - 1)
        tick(desde, pasos)

    def _cerrar(self):
        self._animar(1.0, 0.0, 10, 15)
        self.after(180, self._destruir)

    def _destruir(self):
        self.destroy()
        if self.callback:
            self.callback()


def notificar(parent, tipo, titulo, mensaje, callback=None):
    Notificacion(parent, tipo, titulo, mensaje, callback)


# ============================================================================
# ANIMACIONES
# ============================================================================
class Animaciones:

    @staticmethod
    def fade(ventana, desde, hasta, pasos=15, delay=16, callback=None):
        step = (hasta - desde) / pasos
        def tick(a, n):
            ventana.attributes("-alpha", max(0.0, min(1.0, a)))
            if n > 0:
                ventana.after(delay, tick, a + step, n - 1)
            elif callback:
                callback()
        ventana.attributes("-alpha", desde)
        ventana.after(10, tick, desde + step, pasos - 1)

    @staticmethod
    def slide_in(frame, ventana, direccion="derecha", pasos=20, delay=10):
        ventana.update_idletasks()
        W = ventana.winfo_width()
        H = ventana.winfo_height()
        pad = 40

        ox, oy = {"derecha": (W, 0), "izquierda": (-W, 0), "abajo": (0, H), "arriba": (0, -H)}.get(direccion, (W, 0))

        fx, fy = pad, pad
        sw, sh = W - pad*2, H - pad*2

        frame.place(x=ox + pad, y=oy + pad, width=sw, height=sh)
        frame.lift()

        dx = (fx - (ox + pad)) / pasos
        dy = (fy - (oy + pad)) / pasos

        def tick(p, x, y):
            if p <= pasos:
                frame.place(x=round(x), y=round(y), width=sw, height=sh)
                ventana.after(delay, tick, p+1, x+dx, y+dy)
            else:
                frame.place_forget()
                frame.pack(pady=pad, padx=pad, fill="both", expand=True)
        ventana.after(10, tick, 1, ox+pad+dx, oy+pad+dy)

    @staticmethod
    def pulsar(widget, color_orig, color_alt="#555", veces=2, ms=100):
        def toggle(n, alt):
            widget.configure(fg_color=color_alt if alt else color_orig)
            if n > 0:
                widget.after(ms, toggle, n-1, not alt)
            else:
                widget.configure(fg_color=color_orig)
        toggle(veces*2, True)

    @staticmethod
    def escalonado(widgets, frame, delay=100):
        for w in widgets:
            w.pack_forget()
        def mostrar(i):
            if i < len(widgets):
                widgets[i].pack(pady=8)
                frame.after(delay, mostrar, i+1)
        frame.after(60, mostrar, 0)


# ============================================================================
# APP PRINCIPAL
# ============================================================================
class AppAndamios(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Andamios Torres - Sistema de Producción")
        self.geometry("500x760")
        self.configure(fg_color=COLOR_AZUL_MARINO)
        self.resizable(False, False)

        self.auth = AuthAPIClient()
        self._frame_actual = None
        self._rec_usuario_guardado = None

        Animaciones.fade(self, 0.0, 1.0, pasos=20)
        self.mostrar_login()

    def _limpiar(self):
        if self._frame_actual:
            self._frame_actual.destroy()
            self._frame_actual = None

    def _ir_a(self, construir_fn, direccion="derecha"):
        def hacer():
            self._limpiar()
            frame = construir_fn()
            self._frame_actual = frame
            Animaciones.slide_in(frame, self, direccion=direccion)
            Animaciones.fade(self, 0.55, 1.0, pasos=10)
        Animaciones.fade(self, 1.0, 0.55, pasos=8, callback=hacer)

    # ── Navegación ──────────────────────────────────────────────
    def mostrar_login(self, dir="izquierda"):    self._ir_a(self._build_login,    dir)
    def mostrar_registro(self):                  self._ir_a(self._build_registro, "derecha")
    def mostrar_recuperar(self):                 self._ir_a(self._build_recuperar,"derecha")

    # ── Vista Login ─────────────────────────────────────────────
    def _build_login(self):
        self.geometry("500x760")
        f = ctk.CTkFrame(self, fg_color=COLOR_AZUL_ACENTO, corner_radius=20)

        h = ctk.CTkFrame(f, fg_color="transparent")
        h.pack(pady=(28, 10))
        ctk.CTkLabel(h, text="⚙", font=("Arial", 58), text_color=COLOR_GRIS_CLARO).pack()
        ctk.CTkLabel(h, text="ANDAMIOS", font=("Roboto", 30, "bold"), text_color=COLOR_BLANCO).pack()
        ctk.CTkLabel(h, text="TORRES",   font=("Roboto", 30, "bold"), text_color=COLOR_ROJO).pack()
        ctk.CTkLabel(h, text="Sistema de Producción", font=("Roboto", 15), text_color=COLOR_GRIS_CLARO).pack(pady=(3,0))

        ctk.CTkFrame(f, height=2, fg_color=COLOR_ROJO).pack(fill="x", padx=50, pady=16)
        ctk.CTkLabel(f, text="INICIAR SESIÓN", font=("Roboto", 16, "bold"), text_color=COLOR_BLANCO).pack(pady=(6, 14))

        self.ent_id   = ctk.CTkEntry(f, placeholder_text="👤 Nombre de Usuario", width=320, height=45, font=("Roboto",14), fg_color=COLOR_AZUL_MARINO, border_color=COLOR_ROJO, border_width=2)
        self.ent_pass = ctk.CTkEntry(f, placeholder_text="🔒 Contraseña", show="●", width=320, height=45, font=("Roboto",14), fg_color=COLOR_AZUL_MARINO, border_color=COLOR_ROJO, border_width=2)
        Animaciones.escalonado([self.ent_id, self.ent_pass], f)

        ctk.CTkButton(f, text="¿Olvidaste tu contraseña?", command=self.mostrar_recuperar, width=320, height=26, font=("Roboto",12,"underline"), fg_color="transparent", hover_color=COLOR_AZUL_ACENTO, text_color=COLOR_AMARILLO, cursor="hand2").pack(pady=(12,4))

        self._btn_entrar = ctk.CTkButton(f, text="ENTRAR", command=self._click_entrar, width=320, height=45, font=("Roboto",16,"bold"), fg_color=COLOR_ROJO, hover_color="#b71c1c", corner_radius=10)
        self._btn_entrar.pack(pady=(8, 14))

        ctk.CTkButton(f, text="Registrar Nuevo Usuario", command=self.mostrar_registro, width=320, height=40, font=("Roboto",13), fg_color="transparent", border_width=2, border_color=COLOR_GRIS_CLARO, hover_color=COLOR_AZUL_MARINO, text_color=COLOR_GRIS_CLARO).pack(pady=4)
        ctk.CTkLabel(f, text="© 2026 Andamios Torres S.A. de C.V.", font=("Roboto",10), text_color=COLOR_GRIS_CLARO).pack(side="bottom", pady=14)
        return f

    # ── Vista Registro ───────────────────────────────────────────
    def _build_registro(self):
        self.geometry("500x720")
        f = ctk.CTkFrame(self, fg_color=COLOR_AZUL_ACENTO, corner_radius=20)

        ctk.CTkLabel(f, text="⚙", font=("Arial",48), text_color=COLOR_GRIS_CLARO).pack(pady=(22,0))
        ctk.CTkLabel(f, text="REGISTRO DE PERSONAL", font=("Roboto",20,"bold"), text_color=COLOR_BLANCO).pack(pady=5)
        ctk.CTkFrame(f, height=2, fg_color=COLOR_ROJO).pack(fill="x", padx=50, pady=14)

        self.reg_usuario      = ctk.CTkEntry(f, placeholder_text="👤 Nombre de Usuario",   width=320, height=45, font=("Roboto",13), fg_color=COLOR_AZUL_MARINO, border_color=COLOR_ROJO, border_width=2)
        self.reg_correo       = ctk.CTkEntry(f, placeholder_text="✉ Correo Electrónico",   width=320, height=45, font=("Roboto",13), fg_color=COLOR_AZUL_MARINO, border_color=COLOR_ROJO, border_width=2)
        self.reg_pass         = ctk.CTkEntry(f, placeholder_text="🔒 Contraseña",           show="●", width=320, height=45, font=("Roboto",13), fg_color=COLOR_AZUL_MARINO, border_color=COLOR_ROJO, border_width=2)
        self.reg_pass_confirm = ctk.CTkEntry(f, placeholder_text="🔒 Confirmar Contraseña", show="●", width=320, height=45, font=("Roboto",13), fg_color=COLOR_AZUL_MARINO, border_color=COLOR_ROJO, border_width=2)
        Animaciones.escalonado([self.reg_usuario, self.reg_correo, self.reg_pass, self.reg_pass_confirm], f)

        ctk.CTkButton(f, text="REGISTRARSE", command=self.ejecutar_registro, width=320, height=45, font=("Roboto",14,"bold"), fg_color=COLOR_ROJO, hover_color="#b71c1c", corner_radius=10).pack(pady=20)
        ctk.CTkButton(f, text="← Regresar", command=lambda: self.mostrar_login("izquierda"), width=320, height=40, font=("Roboto",13), fg_color="transparent", border_width=2, border_color=COLOR_GRIS_CLARO, hover_color=COLOR_AZUL_MARINO, text_color=COLOR_GRIS_CLARO).pack()
        return f

    # ── Vista Recuperar ──────────────────────────────────────────
    def _build_recuperar(self):
        self.geometry("500x720")
        self._rec_paso = 1
        f = ctk.CTkFrame(self, fg_color=COLOR_AZUL_ACENTO, corner_radius=20)

        h = ctk.CTkFrame(f, fg_color="transparent")
        h.pack(pady=(22,5))
        self._lbl_icono  = ctk.CTkLabel(h, text="🔑", font=("Arial",48))
        self._lbl_icono.pack()
        self._lbl_titulo = ctk.CTkLabel(h, text="RECUPERAR CONTRASEÑA", font=("Roboto",18,"bold"), text_color=COLOR_BLANCO)
        self._lbl_titulo.pack(pady=(4,0))

        ctk.CTkFrame(f, height=2, fg_color=COLOR_ROJO).pack(fill="x", padx=50, pady=10)

        self._lbl_inst = ctk.CTkLabel(f, text="", font=("Roboto",13), text_color=COLOR_GRIS_CLARO, justify="center")
        self._lbl_inst.pack(pady=(0,4))

        self._form = ctk.CTkFrame(f, fg_color="transparent")
        self._form.pack(fill="x", pady=8)

        self._btn_accion = ctk.CTkButton(f, text="", command=self._procesar_recuperacion, width=320, height=45, font=("Roboto",14,"bold"), corner_radius=10)
        self._btn_accion.pack(pady=18)

        ctk.CTkButton(f, text="← Regresar al Login", command=lambda: self.mostrar_login("izquierda"), width=320, height=40, font=("Roboto",13), fg_color="transparent", border_width=2, border_color=COLOR_GRIS_CLARO, hover_color=COLOR_AZUL_MARINO, text_color=COLOR_GRIS_CLARO).pack()

        self._cargar_paso(1)
        return f

    PASOS = {
        1: ("🔑","RECUPERAR CONTRASEÑA","Ingresa tu usuario y correo\npara recibir el token por email.","ENVIAR TOKEN AL CORREO",COLOR_ROJO,"#b71c1c",COLOR_BLANCO),
        2: ("📧","VERIFICAR TOKEN",      "Revisa tu correo e ingresa\nel token de 4 dígitos.",           "VERIFICAR TOKEN",       COLOR_AMARILLO,"#f57f17","#000000"),
        3: ("✅","NUEVA CONTRASEÑA",     "Token verificado.\nCrea tu nueva contraseña.",                 "GUARDAR CONTRASEÑA",    COLOR_VERDE,"#1b5e20",COLOR_BLANCO),
    }

    def _cargar_paso(self, paso):
        icono, titulo, inst, btn_txt, color, hover, txt_color = self.PASOS[paso]
        self._rec_paso = paso
        self._lbl_icono.configure(text=icono)
        self._lbl_titulo.configure(text=titulo)
        self._lbl_inst.configure(text=inst)
        self._btn_accion.configure(text=btn_txt, fg_color=color, hover_color=hover, text_color=txt_color)

        for w in self._form.winfo_children():
            w.destroy()

        nuevos = []
        if paso == 1:
            self._rec_usuario = ctk.CTkEntry(self._form, placeholder_text="👤 Nombre de Usuario", width=320, height=45, font=("Roboto",13), fg_color=COLOR_AZUL_MARINO, border_color=COLOR_ROJO, border_width=2)
            self._rec_correo  = ctk.CTkEntry(self._form, placeholder_text="✉ Correo Electrónico",  width=320, height=45, font=("Roboto",13), fg_color=COLOR_AZUL_MARINO, border_color=COLOR_ROJO, border_width=2)
            nuevos = [self._rec_usuario, self._rec_correo]
        elif paso == 2:
            self._rec_token = ctk.CTkEntry(self._form, placeholder_text="🔑 Token (4 dígitos)", width=320, height=45, font=("Roboto",13), fg_color=COLOR_AZUL_MARINO, border_color=COLOR_AMARILLO, border_width=2)
            nuevos = [self._rec_token]
        elif paso == 3:
            self._rec_nueva_pass    = ctk.CTkEntry(self._form, placeholder_text="🔒 Nueva Contraseña",    show="●", width=320, height=45, font=("Roboto",13), fg_color=COLOR_AZUL_MARINO, border_color=COLOR_VERDE, border_width=2)
            self._rec_confirma_pass = ctk.CTkEntry(self._form, placeholder_text="🔒 Confirmar Contraseña", show="●", width=320, height=45, font=("Roboto",13), fg_color=COLOR_AZUL_MARINO, border_color=COLOR_VERDE, border_width=2)
            nuevos = [self._rec_nueva_pass, self._rec_confirma_pass]

        Animaciones.escalonado(nuevos, self._form, delay=110)
        Animaciones.pulsar(self._btn_accion, color, "#555", veces=2)

    # ── Handlers ────────────────────────────────────────────────
    def _click_entrar(self):
        Animaciones.pulsar(self._btn_entrar, COLOR_ROJO, "#b71c1c", veces=1, ms=80)
        self.after(180, self.ejecutar_login)

    def ejecutar_login(self):
        u = self.ent_id.get().strip()
        p = self.ent_pass.get()
        if not u or not p:
            notificar(self, "warning", "Campos Vacíos", "Por favor completa\ntodos los campos.")
            return
        r = self.auth.login(u, p)
        if r.get('status') == 'success':
            self.auth.token_jwt = r.get('token')
            notificar(self, "success", "Acceso Concedido", f"Bienvenido/a {u}\nID: {r.get('user_id','N/A')}")
        else:
            notificar(self, "error", "Error de Autenticación", r.get('message') or r.get('detail') or str(r))

    def ejecutar_registro(self):
        u  = self.reg_usuario.get().strip()
        c  = self.reg_correo.get().strip()
        p  = self.reg_pass.get()
        pc = self.reg_pass_confirm.get()
        if not all([u, p, pc]):
            notificar(self, "warning", "Campos Vacíos", "Usuario y contraseñas son obligatorios."); return
        if p != pc:
            notificar(self, "warning", "No Coinciden", "Las contraseñas no son iguales."); return
        if len(p) < 4:
            notificar(self, "warning", "Contraseña Débil", "Mínimo 4 caracteres."); return
        r = self.auth.registrar_usuario(u, c, p)
        if r.get('status') == 'success' or r.get('success'):
            notificar(self, "success", "Registro Exitoso", f"Usuario creado.\n🔑 Token: {r.get('token','N/A')}", callback=lambda: self.mostrar_login("izquierda"))
        else:
            notificar(self, "error", "Error en Registro", r.get('message') or r.get('detail') or str(r))

    def _procesar_recuperacion(self):
        if self._rec_paso == 1:
            u = self._rec_usuario.get().strip()
            c = self._rec_correo.get().strip()
            if not u or not c:
                notificar(self, "warning", "Campos Vacíos", "Completa usuario y correo."); return
            r = self.auth.pedir_token(c)
            if r.get('status') == 'success' or r.get('success'):
                self._rec_usuario_guardado = u
                notificar(self, "info", "Token Enviado", "Revisa tu correo e ingresa\nel token de 4 dígitos.", callback=lambda: self._cargar_paso(2))
            else:
                notificar(self, "error", "Error", r.get('message') or r.get('detail') or str(r))

        elif self._rec_paso == 2:
            t = self._rec_token.get().strip()
            if not t:
                notificar(self, "warning", "Campo Vacío", "Ingresa el token."); return
            try:    ti = int(t)
            except: notificar(self, "error", "Token Inválido", "Solo números."); return
            r = self.auth.verificar_token(ti)
            if r.get('status') == 'success' or r.get('success'):
                self._cargar_paso(3)
            else:
                notificar(self, "error", "Token Incorrecto", r.get('message') or r.get('detail') or str(r))

        elif self._rec_paso == 3:
            np = self._rec_nueva_pass.get()
            cp = self._rec_confirma_pass.get()
            if not np or not cp:
                notificar(self, "warning", "Campos Vacíos", "Completa ambas contraseñas."); return
            if np != cp:
                notificar(self, "error", "No Coinciden", "Las contraseñas no coinciden."); return
            if len(np) < 4:
                notificar(self, "warning", "Contraseña Débil", "Mínimo 4 caracteres."); return
            r = self.auth.cambiar_contrasena(self._rec_usuario_guardado, np)
            if r.get('status') == 'success' or r.get('success'):
                notificar(self, "success", "Contraseña Actualizada", "Ya puedes iniciar sesión.", callback=lambda: self.mostrar_login("izquierda"))
            else:
                notificar(self, "error", "Error", r.get('message') or r.get('detail') or str(r))


if __name__ == "__main__":
    app = AppAndamios()
    app.mainloop()