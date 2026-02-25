import requests
from urllib.parse import quote

# ============================================================================
# MÓDULO: Cliente de la API - Toda la comunicación con el servidor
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
            print("--- LOGIN ---", resultado)
            return resultado
        except Exception as e:
            return {'status': 'error', 'message': f'No se pudo conectar: {e}'}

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
            print("--- REGISTRO ---", resultado)
            return resultado
        except Exception as e:
            return {'status': 'error', 'message': f'No se pudo conectar: {e}'}

    def pedir_token(self, correo: str) -> dict:
        """Solicita el envío del token al correo del usuario"""
        try:
            datos = {"correo_electronico": correo}
            respuesta = requests.post(f"{self.base_url}/auth/pedir_token", json=datos)
            resultado = respuesta.json()
            print("--- PEDIR TOKEN ---", resultado)
            return resultado
        except Exception as e:
            return {'status': 'error', 'message': f'No se pudo conectar: {e}'}

    def verificar_token(self, token: int) -> dict:
        """Verifica el token — la API devuelve {'status':'success', 'user_id': 8}"""
        try:
            datos = {"token": token}
            respuesta = requests.post(f"{self.base_url}/auth/verificar_token", json=datos)
            resultado = respuesta.json()
            print("--- VERIFICAR TOKEN ---", resultado)
            return resultado
        except Exception as e:
            return {'status': 'error', 'message': f'No se pudo conectar: {e}'}

    def cambiar_contrasena(self, user_id: int, nombre_usuario: str, nueva_password: str) -> dict:
        """
        La API espera: { "usuario_id": <int>, "nueva_contraseña": "..." }
        user_id viene del response de verificar_token ('user_id')
        """
        try:
            endpoint = quote("/auth/cambiar_contraseña", safe="/")
            url = f"{self.base_url}{endpoint}"
            datos = {
                "usuario_id": user_id,          # ✅ campo correcto según la API
                "nueva_contraseña": nueva_password
            }
            print(f"--- CAMBIAR CONTRASEÑA ---")
            print(f"URL: {url}")
            print(f"Datos: {datos}")
            respuesta = requests.post(url, json=datos, timeout=5)
            print(f"HTTP Status: {respuesta.status_code}")
            print(f"Body: '{respuesta.text}'")

            # La API puede responder con body vacío en éxito
            if not respuesta.text.strip():
                if respuesta.status_code in (200, 201, 204):
                    return {"status": "success", "message": "Contraseña actualizada."}
                else:
                    return {"status": "error", "message": f"Error HTTP {respuesta.status_code}"}

            return respuesta.json()
        except Exception as e:
            print(f"Error: {e}")
            return {"status": "error", "message": f"Error: {e}"}