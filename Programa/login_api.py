import customtkinter as ctk
from tkinter import messagebox
import requests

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


# ============================================================================
# MÓDULO: Cliente de la API
# ============================================================================
class AuthAPIClient:
    def __init__(self):
        self.base_url = "http://192.168.137.50:8000"
        self.token_jwt = None

    def login(self, nombre_usuario: str, password: str) -> dict:
        try:
            datos = {"usuario": nombre_usuario, "contraseña": password}
            respuesta = requests.post(f"{self.base_url}/auth/login", json=datos)
            resultado = respuesta.json()
            print("--- RESPUESTA DE LA API (LOGIN) ---")
            print(resultado)
            print("-----------------------------------")
            return resultado
        except requests.exceptions.RequestException:
            return {'status': 'error', 'message': 'No se pudo conectar al servidor API.'}

    def registrar_usuario(self, nombre_usuario: str, correo: str, password: str) -> dict:
        try:
            datos = {
                "usuario": nombre_usuario,
                "email": correo,
                "contraseña": password,
                "estado_cuenta": "I"
            }
            respuesta = requests.post(f"{self.base_url}/auth/registro", json=datos)
            resultado = respuesta.json()
            print("--- RESPUESTA DE LA API (REGISTRO) ---")
            print(resultado)
            return resultado
        except requests.exceptions.RequestException:
            return {'status': 'error', 'message': 'No se pudo conectar al servidor API.'}

    def verificar_token(self, token: int) -> dict:
        """Verifica el token del usuario (solo recibe el token)"""
        try:
            datos = {"token": token}
            respuesta = requests.post(f"{self.base_url}/auth/verificar_token", json=datos)
            resultado = respuesta.json()
            print("--- RESPUESTA DE LA API (VERIFICAR TOKEN) ---")
            print(resultado)
            return resultado
        except requests.exceptions.RequestException:
            return {'status': 'error', 'message': 'No se pudo conectar al servidor API.'}

    def cambiar_contrasena(self, nombre_usuario: str, nueva_password: str) -> dict:
        try:
            datos = {
                "usuario": nombre_usuario,
                "nueva_contraseña": nueva_password
            }
            respuesta = requests.post(f"{self.base_url}/auth/cambiar-contrasena", json=datos)
            resultado = respuesta.json()
            print("--- RESPUESTA DE LA API (CAMBIAR CONTRASEÑA) ---")
            print(resultado)
            return resultado
        except requests.exceptions.RequestException:
            return {'status': 'error', 'message': 'No se pudo conectar al servidor API.'}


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

    # ======================== VISTAS ========================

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

        separador = ctk.CTkFrame(frame_login, height=2, fg_color=COLOR_ROJO)
        separador.pack(fill="x", padx=50, pady=20)

        ctk.CTkLabel(frame_login, text="INICIAR SESIÓN", font=("Roboto", 18, "bold"), text_color=COLOR_BLANCO).pack(pady=(10, 20))

        self.ent_id = ctk.CTkEntry(
            frame_login, placeholder_text="👤 Nombre de Usuario", width=320, height=45,
            font=("Roboto", 14), fg_color=COLOR_AZUL_MARINO, border_color=COLOR_ROJO, border_width=2
        )
        self.ent_id.pack(pady=10)

        self.ent_pass = ctk.CTkEntry(
            frame_login, placeholder_text="🔒 Contraseña", show="●", width=320, height=45,
            font=("Roboto", 14), fg_color=COLOR_AZUL_MARINO, border_color=COLOR_ROJO, border_width=2
        )
        self.ent_pass.pack(pady=10)

        ctk.CTkButton(
            frame_login, text="¿Olvidaste tu contraseña?", command=self.mostrar_recuperar,
            width=320, height=28, font=("Roboto", 12, "underline"), fg_color="transparent",
            hover_color=COLOR_AZUL_ACENTO, text_color=COLOR_AMARILLO, cursor="hand2"
        ).pack(pady=(0, 10))

        ctk.CTkButton(
            frame_login, text="ENTRAR", command=self.ejecutar_login,
            width=320, height=45, font=("Roboto", 16, "bold"), fg_color=COLOR_ROJO,
            hover_color="#b71c1c", corner_radius=10
        ).pack(pady=(10, 20))

        ctk.CTkButton(
            frame_login, text="Registrar Nuevo Usuario", command=self.mostrar_registro,
            width=320, height=40, font=("Roboto", 13), fg_color="transparent",
            border_width=2, border_color=COLOR_GRIS_CLARO, hover_color=COLOR_AZUL_MARINO,
            text_color=COLOR_GRIS_CLARO
        ).pack(pady=10)

        ctk.CTkLabel(frame_login, text="© 2026 Andamios Torres S.A. de C.V.",
                     font=("Roboto", 10), text_color=COLOR_GRIS_CLARO).pack(side="bottom", pady=20)

    # ======================== VISTA DE REGISTRO ========================

    def mostrar_registro(self):
        self.limpiar_ventana()
        self.geometry("500x700")

        frame_registro = ctk.CTkFrame(self, fg_color=COLOR_AZUL_ACENTO, corner_radius=20)
        frame_registro.pack(pady=30, padx=40, fill="both", expand=True)

        header_frame = ctk.CTkFrame(frame_registro, fg_color="transparent")
        header_frame.pack(pady=(20, 10))

        ctk.CTkLabel(header_frame, text="⚙", font=("Arial", 50), text_color=COLOR_GRIS_CLARO).pack()
        ctk.CTkLabel(header_frame, text="REGISTRO DE PERSONAL", font=("Roboto", 22, "bold"), text_color=COLOR_BLANCO).pack(pady=5)

        separador = ctk.CTkFrame(frame_registro, height=2, fg_color=COLOR_ROJO)
        separador.pack(fill="x", padx=50, pady=15)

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

    # ======================== VISTA DE RECUPERACIÓN ========================
    # Diseño original: usuario + correo + token visibles desde el inicio
    # Al verificar OK → cambia a formulario de nueva contraseña

    def mostrar_recuperar(self):
        self.limpiar_ventana()
        self.geometry("500x750")

        self._rec_paso = 1
        self._rec_usuario_guardado = None

        self._frame_rec = ctk.CTkFrame(self, fg_color=COLOR_AZUL_ACENTO, corner_radius=20)
        self._frame_rec.pack(pady=30, padx=40, fill="both", expand=True)

        header_frame = ctk.CTkFrame(self._frame_rec, fg_color="transparent")
        header_frame.pack(pady=(20, 10))

        self._lbl_icono_rec = ctk.CTkLabel(header_frame, text="🔑", font=("Arial", 50))
        self._lbl_icono_rec.pack()

        self._lbl_titulo_rec = ctk.CTkLabel(header_frame, text="RECUPERAR CONTRASEÑA", font=("Roboto", 20, "bold"), text_color=COLOR_BLANCO)
        self._lbl_titulo_rec.pack(pady=5)

        separador = ctk.CTkFrame(self._frame_rec, height=2, fg_color=COLOR_ROJO)
        separador.pack(fill="x", padx=50, pady=10)

        self._lbl_instruccion = ctk.CTkLabel(
            self._frame_rec,
            text="Ingresa tus datos y el token de 4 dígitos.",
            font=("Roboto", 13), text_color=COLOR_GRIS_CLARO
        )
        self._lbl_instruccion.pack(pady=5)

        self._form_rec = ctk.CTkFrame(self._frame_rec, fg_color="transparent")
        self._form_rec.pack(fill="x", pady=10)

        # ── Muestra los 3 campos desde el inicio (diseño original) ──
        self._render_recuperar_paso1()

        self._btn_rec_accion = ctk.CTkButton(
            self._frame_rec, text="VERIFICAR IDENTIDAD", command=self._procesar_recuperacion,
            width=320, height=45, font=("Roboto", 15, "bold"), fg_color=COLOR_ROJO,
            hover_color="#b71c1c", corner_radius=10
        )
        self._btn_rec_accion.pack(pady=20)

        ctk.CTkButton(
            self._frame_rec, text="← Regresar al Login", command=self.mostrar_login,
            width=320, height=40, font=("Roboto", 13), fg_color="transparent", border_width=2,
            border_color=COLOR_GRIS_CLARO, hover_color=COLOR_AZUL_MARINO, text_color=COLOR_GRIS_CLARO
        ).pack()

    def _render_recuperar_paso1(self):
        """3 campos visibles desde el inicio: usuario, correo y token"""
        for w in self._form_rec.winfo_children():
            w.destroy()

        self._rec_usuario = ctk.CTkEntry(
            self._form_rec, placeholder_text="👤 Nombre de Usuario", width=320, height=45,
            font=("Roboto", 13), fg_color=COLOR_AZUL_MARINO, border_color=COLOR_ROJO, border_width=2
        )
        self._rec_usuario.pack(pady=8)

        self._rec_correo = ctk.CTkEntry(
            self._form_rec, placeholder_text="✉ Correo Electrónico", width=320, height=45,
            font=("Roboto", 13), fg_color=COLOR_AZUL_MARINO, border_color=COLOR_ROJO, border_width=2
        )
        self._rec_correo.pack(pady=8)

        self._rec_token = ctk.CTkEntry(
            self._form_rec, placeholder_text="🔑 Token (4 dígitos)", width=320, height=45,
            font=("Roboto", 13), fg_color=COLOR_AZUL_MARINO, border_color=COLOR_ROJO, border_width=2
        )
        self._rec_token.pack(pady=8)

    def _render_recuperar_paso2(self):
        """Después de verificar: campos de nueva contraseña"""
        for w in self._form_rec.winfo_children():
            w.destroy()

        self._lbl_icono_rec.configure(text="✅")
        self._lbl_titulo_rec.configure(text="NUEVA CONTRASEÑA")
        self._lbl_instruccion.configure(text="Identidad verificada. Crea tu nueva contraseña.")
        self._btn_rec_accion.configure(text="GUARDAR CONTRASEÑA", fg_color=COLOR_VERDE, hover_color="#1b5e20")

        self._rec_nueva_pass = ctk.CTkEntry(
            self._form_rec, placeholder_text="🔒 Nueva Contraseña", show="●", width=320, height=45,
            font=("Roboto", 13), fg_color=COLOR_AZUL_MARINO, border_color=COLOR_VERDE, border_width=2
        )
        self._rec_nueva_pass.pack(pady=8)

        self._rec_confirma_pass = ctk.CTkEntry(
            self._form_rec, placeholder_text="🔒 Confirmar Contraseña", show="●", width=320, height=45,
            font=("Roboto", 13), fg_color=COLOR_AZUL_MARINO, border_color=COLOR_VERDE, border_width=2
        )
        self._rec_confirma_pass.pack(pady=8)

    # ======================== CONTROLADORES ========================

    def ejecutar_login(self):
        nombre_usuario = self.ent_id.get().strip()
        password = self.ent_pass.get()

        if not nombre_usuario or not password:
            messagebox.showwarning("Campos Vacíos", "Por favor completa todos los campos")
            return

        resultado = self.auth.login(nombre_usuario, password)

        # ✅ La API devuelve: {'status': 'success', 'user_id': 8, 'token': '...JWT...'}
        if resultado.get('status') == 'success':
            self.auth.token_jwt = resultado.get('token')
            messagebox.showinfo(
                "✓ Acceso Concedido",
                f"Bienvenido/a {nombre_usuario}\n\nID de Usuario: {resultado.get('user_id', 'N/A')}"
            )
            # TODO: self.mostrar_menu_principal()
        else:
            mensaje_error = (
                resultado.get('message') or
                resultado.get('detail') or
                resultado.get('error') or
                f"Respuesta de API: {resultado}"
            )
            messagebox.showerror("✗ Error de Autenticación", mensaje_error)

    def ejecutar_registro(self):
        nombre_usuario = self.reg_usuario.get().strip()
        correo = self.reg_correo.get().strip()
        password = self.reg_pass.get()
        password_confirm = self.reg_pass_confirm.get()

        if not all([nombre_usuario, password, password_confirm]):
            messagebox.showwarning("Campos Vacíos", "Nombre de usuario y contraseñas son obligatorios")
            return

        if password != password_confirm:
            messagebox.showwarning("Contraseñas no coinciden", "Las contraseñas ingresadas no son iguales")
            return

        if len(password) < 4:
            messagebox.showwarning("Contraseña Débil", "La contraseña debe tener al menos 4 caracteres")
            return

        resultado = self.auth.registrar_usuario(nombre_usuario, correo, password)

        if resultado.get('status') == 'success' or resultado.get('success'):
            messagebox.showinfo(
                "✓ Registro Exitoso",
                f"Usuario creado correctamente.\n\n"
                f"🔑 TU TOKEN DE ACCESO: {resultado.get('token', 'N/A')}\n\n"
                f"⚠ Guárdalo en un lugar seguro. Lo necesitarás si olvidas tu contraseña."
            )
            self.mostrar_login()
        else:
            msg = resultado.get('message') or resultado.get('detail') or str(resultado)
            messagebox.showerror("Error en Registro", msg)

    def _procesar_recuperacion(self):
        # ── PASO 1: Verificar identidad con usuario + correo + token ──────────
        if self._rec_paso == 1:
            usuario = self._rec_usuario.get().strip()
            correo = self._rec_correo.get().strip()
            token_str = self._rec_token.get().strip()

            if not all([usuario, correo, token_str]):
                messagebox.showwarning("Campos Vacíos", "Por favor, completa todos los campos.")
                return

            try:
                token_int = int(token_str)
            except ValueError:
                messagebox.showerror("Token Inválido", "El token debe contener solo números.")
                return

            # ✅ La API solo necesita el token para verificar
            resultado = self.auth.verificar_token(token_int)

            if resultado.get('status') == 'success' or resultado.get('success'):
                self._rec_usuario_guardado = usuario
                self._rec_paso = 2
                self._render_recuperar_paso2()
            else:
                msg = resultado.get('message') or resultado.get('detail') or str(resultado)
                messagebox.showerror("Error de Verificación", msg)

        # ── PASO 2: Guardar nueva contraseña ──────────────────────────────────
        elif self._rec_paso == 2:
            nueva_pass = self._rec_nueva_pass.get()
            confirma_pass = self._rec_confirma_pass.get()

            if not nueva_pass or not confirma_pass:
                messagebox.showwarning("Campos Vacíos", "Completa ambas contraseñas.")
                return

            if nueva_pass != confirma_pass:
                messagebox.showerror("No Coinciden", "Las contraseñas no coinciden.")
                return

            if len(nueva_pass) < 4:
                messagebox.showwarning("Contraseña Débil", "La contraseña debe tener al menos 4 caracteres.")
                return

            resultado = self.auth.cambiar_contrasena(self._rec_usuario_guardado, nueva_pass)

            if resultado.get('status') == 'success' or resultado.get('success'):
                messagebox.showinfo("✅ Éxito", "Contraseña actualizada y cuenta reactivada.\nYa puedes iniciar sesión.")
                self.mostrar_login()
            else:
                msg = resultado.get('message') or resultado.get('detail') or str(resultado)
                messagebox.showerror("Error", msg)


if __name__ == "__main__":
    app = AppAndamios()
    app.mainloop()