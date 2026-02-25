============================================================================

# MÓDULO: Interfaz de Usuario — Andamios Torres

# Importa la lógica desde logica_auth.py

# ============================================================================



import customtkinter as ctk

from tkinter import messagebox

from logica_auth import AuthLogic   # ← Importamos solo la lógica



# --- CONFIGURACIÓN DE COLORES CORPORATIVOS ANDAMIOS TORRES ---

ctk.set_appearance_mode("dark")

ctk.set_default_color_theme("blue")



COLOR_AZUL_MARINO = "#1a2b4a"

COLOR_ROJO        = "#d32f2f"

COLOR_GRIS_CLARO  = "#e0e0e0"

COLOR_BLANCO      = "#ffffff"

COLOR_AZUL_ACENTO = "#2c3e50"

COLOR_AMARILLO    = "#f9a825"

COLOR_VERDE       = "#2e7d32"





# ============================================================================

# APLICACIÓN PRINCIPAL (solo UI)

# ============================================================================

class AppAndamios(ctk.CTk):



    def __init__(self):

        super().__init__()

        self.title("Andamios Torres - Sistema de Producción")

        self.geometry("500x750")

        self.configure(fg_color=COLOR_AZUL_MARINO)

        self.resizable(False, False)



        # Instancia de la lógica (conexión a BD)

        self.auth = AuthLogic()



        self.mostrar_login()



    def limpiar_ventana(self):

        for widget in self.winfo_children():

            widget.destroy()



    # =========================================================================

    # VISTA: LOGIN

    # =========================================================================



    def mostrar_login(self):

        self.limpiar_ventana()

        self.geometry("500x750")



        frame = ctk.CTkFrame(self, fg_color=COLOR_AZUL_ACENTO, corner_radius=20)

        frame.pack(pady=40, padx=40, fill="both", expand=True)



        header = ctk.CTkFrame(frame, fg_color="transparent")

        header.pack(pady=(30, 10))



        ctk.CTkLabel(header, text="⚙",           font=("Arial", 60),       text_color=COLOR_GRIS_CLARO).pack()

        ctk.CTkLabel(header, text="ANDAMIOS",     font=("Roboto", 32, "bold"), text_color=COLOR_BLANCO).pack()

        ctk.CTkLabel(header, text="TORRES",       font=("Roboto", 32, "bold"), text_color=COLOR_ROJO).pack()

        ctk.CTkLabel(header, text="Sistema de Producción", font=("Roboto", 18), text_color=COLOR_GRIS_CLARO).pack(pady=(5, 0))



        ctk.CTkFrame(frame, height=2, fg_color=COLOR_ROJO).pack(fill="x", padx=50, pady=20)

        ctk.CTkLabel(frame, text="INICIAR SESIÓN", font=("Roboto", 18, "bold"), text_color=COLOR_BLANCO).pack(pady=(10, 20))



        self.ent_usuario = ctk.CTkEntry(frame, placeholder_text="👤 Nombre de Usuario",

            width=320, height=45, font=("Roboto", 14),

            fg_color=COLOR_AZUL_MARINO, border_color=COLOR_ROJO, border_width=2)

        self.ent_usuario.pack(pady=10)



        self.ent_pass = ctk.CTkEntry(frame, placeholder_text="🔒 Contraseña", show="●",

            width=320, height=45, font=("Roboto", 14),

            fg_color=COLOR_AZUL_MARINO, border_color=COLOR_ROJO, border_width=2)

        self.ent_pass.pack(pady=10)



        ctk.CTkButton(frame, text="¿Olvidaste tu contraseña?", command=self.mostrar_recuperar,

            width=320, height=28, font=("Roboto", 12, "underline"),

            fg_color="transparent", hover_color=COLOR_AZUL_ACENTO,

            text_color=COLOR_AMARILLO, cursor="hand2").pack(pady=(0, 10))



        ctk.CTkButton(frame, text="ENTRAR", command=self.ejecutar_login,

            width=320, height=45, font=("Roboto", 16, "bold"),

            fg_color=COLOR_ROJO, hover_color="#b71c1c", corner_radius=10).pack(pady=(10, 20))



        ctk.CTkButton(frame, text="Registrar Nuevo Usuario", command=self.mostrar_registro,

            width=320, height=40, font=("Roboto", 13), fg_color="transparent",

            border_width=2, border_color=COLOR_GRIS_CLARO,

            hover_color=COLOR_AZUL_MARINO, text_color=COLOR_GRIS_CLARO).pack(pady=10)



        ctk.CTkLabel(frame, text="© 2026 Andamios Torres S.A. de C.V.",

            font=("Roboto", 10), text_color=COLOR_GRIS_CLARO).pack(side="bottom", pady=20)



    # =========================================================================

    # VISTA: REGISTRO

    # =========================================================================



    def mostrar_registro(self):

        self.limpiar_ventana()

        self.geometry("500x700")



        frame = ctk.CTkFrame(self, fg_color=COLOR_AZUL_ACENTO, corner_radius=20)

        frame.pack(pady=30, padx=40, fill="both", expand=True)



        ctk.CTkLabel(frame, text="⚙", font=("Arial", 50), text_color=COLOR_GRIS_CLARO).pack(pady=(20, 0))

        ctk.CTkLabel(frame, text="REGISTRO DE PERSONAL", font=("Roboto", 22, "bold"), text_color=COLOR_BLANCO).pack(pady=5)

        ctk.CTkFrame(frame, height=2, fg_color=COLOR_ROJO).pack(fill="x", padx=50, pady=15)



        self.reg_usuario = ctk.CTkEntry(frame, placeholder_text="👤 Nombre de Usuario",

            width=320, height=45, font=("Roboto", 13),

            fg_color=COLOR_AZUL_MARINO, border_color=COLOR_ROJO, border_width=2)

        self.reg_usuario.pack(pady=8)



        self.reg_correo = ctk.CTkEntry(frame, placeholder_text="✉ Correo Electrónico",

            width=320, height=45, font=("Roboto", 13),

            fg_color=COLOR_AZUL_MARINO, border_color=COLOR_ROJO, border_width=2)

        self.reg_correo.pack(pady=8)



        self.reg_pass = ctk.CTkEntry(frame, placeholder_text="🔒 Contraseña", show="●",

            width=320, height=45, font=("Roboto", 13),

            fg_color=COLOR_AZUL_MARINO, border_color=COLOR_ROJO, border_width=2)

        self.reg_pass.pack(pady=8)



        self.reg_pass_confirm = ctk.CTkEntry(frame, placeholder_text="🔒 Confirmar Contraseña", show="●",

            width=320, height=45, font=("Roboto", 13),

            fg_color=COLOR_AZUL_MARINO, border_color=COLOR_ROJO, border_width=2)

        self.reg_pass_confirm.pack(pady=8)



        ctk.CTkButton(frame, text="REGISTRARSE", command=self.ejecutar_registro,

            width=320, height=45, font=("Roboto", 15, "bold"),

            fg_color=COLOR_ROJO, hover_color="#b71c1c", corner_radius=10).pack(pady=20)



        ctk.CTkButton(frame, text="← Regresar", command=self.mostrar_login,

            width=320, height=40, font=("Roboto", 13), fg_color="transparent",

            border_width=2, border_color=COLOR_GRIS_CLARO,

            hover_color=COLOR_AZUL_MARINO, text_color=COLOR_GRIS_CLARO).pack()



    # =========================================================================

    # VISTA: RECUPERAR CONTRASEÑA (2 pasos)

    #

    #  Paso 1 🔑 → Usuario + Correo + Token  →  [VERIFICAR IDENTIDAD]

    #  Paso 2 ✅ → Nueva contraseña          →  [GUARDAR CONTRASEÑA]

    # =========================================================================



    def mostrar_recuperar(self):

        self.limpiar_ventana()

        self.geometry("500x750")



        self._rec_paso       = 1

        self._rec_id_usuario = None   # Se guarda el idUsuario tras verificar



        self._frame_rec = ctk.CTkFrame(self, fg_color=COLOR_AZUL_ACENTO, corner_radius=20)

        self._frame_rec.pack(pady=30, padx=40, fill="both", expand=True)



        header = ctk.CTkFrame(self._frame_rec, fg_color="transparent")

        header.pack(pady=(20, 5))



        self._lbl_icono      = ctk.CTkLabel(header, text="🔑", font=("Arial", 50))

        self._lbl_icono.pack()



        self._lbl_titulo     = ctk.CTkLabel(header, text="RECUPERAR CONTRASEÑA",

            font=("Roboto", 20, "bold"), text_color=COLOR_BLANCO)

        self._lbl_titulo.pack(pady=(5, 0))



        ctk.CTkFrame(self._frame_rec, height=2, fg_color=COLOR_ROJO).pack(fill="x", padx=50, pady=10)



        self._lbl_instruccion = ctk.CTkLabel(self._frame_rec,

            text="Ingresa tus datos y el token de 4 dígitos.",

            font=("Roboto", 13), text_color=COLOR_GRIS_CLARO)

        self._lbl_instruccion.pack(pady=5)



        self._form = ctk.CTkFrame(self._frame_rec, fg_color="transparent")

        self._form.pack(fill="x", pady=10)



        self._btn_accion = ctk.CTkButton(self._frame_rec, text="VERIFICAR IDENTIDAD",

            command=self._procesar_recuperacion,

            width=320, height=45, font=("Roboto", 15, "bold"),

            fg_color=COLOR_ROJO, hover_color="#b71c1c", corner_radius=10)

        self._btn_accion.pack(pady=20)



        ctk.CTkButton(self._frame_rec, text="← Regresar al Login", command=self.mostrar_login,

            width=320, height=40, font=("Roboto", 13), fg_color="transparent",

            border_width=2, border_color=COLOR_GRIS_CLARO,

            hover_color=COLOR_AZUL_MARINO, text_color=COLOR_GRIS_CLARO).pack()



        self._render_paso1()



    def _render_paso1(self):

        """Paso 1: usuario + correo + token"""

        for w in self._form.winfo_children():

            w.destroy()



        self._lbl_icono.configure(text="🔑")

        self._lbl_titulo.configure(text="RECUPERAR CONTRASEÑA")

        self._lbl_instruccion.configure(text="Ingresa tus datos y el token de 4 dígitos.")

        self._btn_accion.configure(text="VERIFICAR IDENTIDAD",

            fg_color=COLOR_ROJO, hover_color="#b71c1c", text_color=COLOR_BLANCO)



        self._inp_usuario = ctk.CTkEntry(self._form, placeholder_text="👤 Nombre de Usuario",

            width=320, height=45, font=("Roboto", 13),

            fg_color=COLOR_AZUL_MARINO, border_color=COLOR_ROJO, border_width=2)

        self._inp_usuario.pack(pady=8)



        self._inp_correo = ctk.CTkEntry(self._form, placeholder_text="✉ Correo Electrónico",

            width=320, height=45, font=("Roboto", 13),

            fg_color=COLOR_AZUL_MARINO, border_color=COLOR_ROJO, border_width=2)

        self._inp_correo.pack(pady=8)



        self._inp_token = ctk.CTkEntry(self._form, placeholder_text="🔑 Token (4 dígitos)",

            width=320, height=45, font=("Roboto", 13),

            fg_color=COLOR_AZUL_MARINO, border_color=COLOR_ROJO, border_width=2)

        self._inp_token.pack(pady=8)



    def _render_paso2(self):

        """Paso 2: nueva contraseña"""

        for w in self._form.winfo_children():

            w.destroy()



        self._lbl_icono.configure(text="✅")

        self._lbl_titulo.configure(text="NUEVA CONTRASEÑA")

        self._lbl_instruccion.configure(text="Identidad verificada. Crea tu nueva contraseña.")

        self._btn_accion.configure(text="GUARDAR CONTRASEÑA",

            fg_color=COLOR_VERDE, hover_color="#1b5e20", text_color=COLOR_BLANCO)



        self._inp_nueva_pass = ctk.CTkEntry(self._form, placeholder_text="🔒 Nueva Contraseña", show="●",

            width=320, height=45, font=("Roboto", 13),

            fg_color=COLOR_AZUL_MARINO, border_color=COLOR_VERDE, border_width=2)

        self._inp_nueva_pass.pack(pady=8)



        self._inp_confirma_pass = ctk.CTkEntry(self._form, placeholder_text="🔒 Confirmar Contraseña", show="●",

            width=320, height=45, font=("Roboto", 13),

            fg_color=COLOR_AZUL_MARINO, border_color=COLOR_VERDE, border_width=2)

        self._inp_confirma_pass.pack(pady=8)



    # =========================================================================

    # CONTROLADORES

    # =========================================================================



    def ejecutar_login(self):

        usuario  = self.ent_usuario.get().strip()

        password = self.ent_pass.get()



        if not usuario or not password:

            messagebox.showwarning("Campos Vacíos", "Por favor completa todos los campos")

            return



        resultado = self.auth.login(usuario, password)



        if resultado.get('success'):

            user = resultado.get('user', {})

            messagebox.showinfo("✓ Acceso Concedido",

                f"Bienvenido/a {user.get('nombre', usuario)}\n\n"

                f"Rol:    {user.get('rango', 'N/A')}\n"

                f"Puesto: {user.get('puesto', 'N/A')}")

            # TODO: self.mostrar_menu_principal(user)



        elif resultado.get('bloqueado'):

            messagebox.showerror("🔒 Cuenta Bloqueada",

                "Tu cuenta ha sido bloqueada por seguridad.\n\n"

                "Contacta al Subdirector General.")

        else:

            messagebox.showerror("✗ Error de Autenticación",

                resultado.get('message', 'Credenciales incorrectas.'))



    def ejecutar_registro(self):

        usuario          = self.reg_usuario.get().strip()

        correo           = self.reg_correo.get().strip()

        password         = self.reg_pass.get()

        password_confirm = self.reg_pass_confirm.get()



        if not all([usuario, password, password_confirm]):

            messagebox.showwarning("Campos Vacíos", "Usuario y contraseñas son obligatorios")

            return

        if password != password_confirm:

            messagebox.showwarning("Contraseñas no coinciden", "Las contraseñas no son iguales")

            return

        if len(password) < 4:

            messagebox.showwarning("Contraseña Débil", "Mínimo 4 caracteres")

            return



        resultado = self.auth.registrar_usuario(usuario, correo, password)



        if resultado.get('success'):

            messagebox.showinfo("✓ Registro Exitoso",

                f"Usuario creado correctamente.\n\n"

                f"🔑 TU TOKEN DE ACCESO: {resultado.get('token', 'N/A')}\n\n"

                f"⚠ Guárdalo. Lo necesitarás si olvidas tu contraseña.")

            self.mostrar_login()

        else:

            messagebox.showerror("Error en Registro", resultado.get('message', 'Error desconocido'))



    def _procesar_recuperacion(self):

        # ── PASO 1: Verificar identidad ───────────────────────────────────────

        if self._rec_paso == 1:

            usuario   = self._inp_usuario.get().strip()

            correo    = self._inp_correo.get().strip()

            token_str = self._inp_token.get().strip()



            if not all([usuario, correo, token_str]):

                messagebox.showwarning("Campos Vacíos", "Completa todos los campos.")

                return

            try:

                token_int = int(token_str)

            except ValueError:

                messagebox.showerror("Token Inválido", "El token debe contener solo números.")

                return



            resultado = self.auth.verificar_token(usuario, correo, token_int)



            if resultado.get('success'):

                self._rec_id_usuario = resultado.get('idUsuario')  # Guardamos el ID

                self._rec_paso = 2

                self._render_paso2()

            else:

                messagebox.showerror("Error de Verificación",

                    resultado.get('message', 'Datos incorrectos.'))



        # ── PASO 2: Guardar nueva contraseña ──────────────────────────────────

        elif self._rec_paso == 2:

            nueva    = self._inp_nueva_pass.get()

            confirma = self._inp_confirma_pass.get()



            if not nueva or not confirma:

                messagebox.showwarning("Campos Vacíos", "Completa ambas contraseñas.")

                return

            if nueva != confirma:

                messagebox.showerror("No Coinciden", "Las contraseñas no coinciden.")

                return

            if len(nueva) < 4:

                messagebox.showwarning("Contraseña Débil", "Mínimo 4 caracteres.")

                return



            # Llama a la lógica con idUsuario (int) y nueva contraseña

            resultado = self.auth.cambiar_contrasena(self._rec_id_usuario, nueva)



            if resultado.get('success'):

                messagebox.showinfo("✅ Éxito",

                    "Contraseña actualizada y cuenta reactivada.\nYa puedes iniciar sesión.")

                self.mostrar_login()

            else:

                messagebox.showerror("Error", resultado.get('message', 'No se pudo actualizar.'))





# ============================================================================

if __name__ == "__main__":

    app = AppAndamios()

    app.mainloop()\