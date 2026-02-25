import requests
from urllib.parse import quote


# ============================================================================
# MÓDULO: Cliente de la API de autenticación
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

    def pedir_token(self, correo: str) -> dict:
        """Solicita el envío del token al correo del usuario"""
        try:
            datos = {"correo_electronico": correo}
            respuesta = requests.post(f"{self.base_url}/auth/pedir_token", json=datos)
            resultado = respuesta.json()
            print("--- RESPUESTA DE LA API (PEDIR TOKEN) ---")
            print(resultado)
            return resultado
        except requests.exceptions.RequestException:
            return {'status': 'error', 'message': 'No se pudo conectar al servidor API.'}

    def verificar_token(self, token: int) -> dict:
        """Verifica el token recibido por correo"""
        try:
            datos = {"token": token}
            respuesta = requests.post("http://192.168.137.50:8000/auth/verificar_token", json=datos)
            resultado = respuesta.json()
            print("--- RESPUESTA DE LA API (VERIFICAR TOKEN) ---")
            print(resultado)
            return resultado
        except requests.exceptions.RequestException:
            return {'status': 'error', 'message': 'No se pudo conectar al servidor API.'}

    def cambiar_contrasena(self, nombre_usuario: str, nueva_password: str) -> dict:
        try:
            # ✅ urllib.parse.quote codifica la ñ correctamente en la URL
            endpoint = quote("/auth/cambiar_contraseña", safe="/")
            url = f"http://192.168.137.50:8000{endpoint}"
            datos = {
                "usuario": nombre_usuario,
                "nueva_contraseña": nueva_password
            }
            print(f"URL: {url}")
            print(f"Datos: {datos}")
            respuesta = requests.post(url, json=datos, timeout=5)
            print(f"HTTP Status: {respuesta.status_code}")
            print(f"Body: '{respuesta.text}'")
            # Respuesta vacia con 200/204 = exito
            if respuesta.status_code in (200, 201, 204) and not respuesta.text.strip():
                return {"status": "success", "message": "Contrasena actualizada correctamente."}
            resultado = respuesta.json()
            print("--- RESPUESTA CAMBIAR CONTRASENA ---")
            print(resultado)
            return resultado
        except Exception as e:
            print(f"Error: {e}")
            return {"status": "error", "message": f"Error: {e}"}
