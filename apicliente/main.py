from fastapi import FastAPI
from pydantic import BaseModel

# Importamos tu clase desde el otro archivo (asumiendo que lo llamaste auth_logic.py)
from auth_logic import AuthLogic

# Inicializamos la aplicación de FastAPI
app = FastAPI(title="API de Autenticación - Andamios Torres")

# Instanciamos tu clase de backend
db_logic = AuthLogic()

# ==========================================
# 1. MODELOS DE DATOS (Lo que envía el Frontend)
# ==========================================
class LoginRequest(BaseModel):
    nombre_usuario: str
    password: str

class RegistroRequest(BaseModel):
    nombre_usuario: str
    correo: str
    password: str

class VerificarTokenRequest(BaseModel):
    nombre_usuario: str
    correo: str
    token: int

class CambiarPasswordRequest(BaseModel):
    id_usuario: int
    nueva_password: str

# ==========================================
# 2. RUTAS DE LA API (Endpoints)
# ==========================================

@app.post("/api/login")
def iniciar_sesion(request: LoginRequest):
    # Llama a tu función login
    resultado = db_logic.login(request.nombre_usuario, request.password)
    return resultado

@app.post("/api/registro")
def registrar_usuario(request: RegistroRequest):
    # Llama a tu función registrar_usuario
    resultado = db_logic.registrar_usuario(request.nombre_usuario, request.correo, request.password)
    return resultado

@app.post("/api/verificar-token")
def verificar_token(request: VerificarTokenRequest):
    # Llama a tu función verificar_token
    resultado = db_logic.verificar_token(request.nombre_usuario, request.correo, request.token)
    return resultado

@app.post("/api/cambiar-contrasena")
def cambiar_contrasena(request: CambiarPasswordRequest):
    # Llama a tu función cambiar_contrasena
    resultado = db_logic.cambiar_contrasena(request.id_usuario, request.nueva_password)
    return resultado