# ============================================================================
# API FASTAPI - ANDAMIOS TORRES
# Endpoints para autenticación y gestión de datos
# ============================================================================

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional
import uvicorn

from auth_logic import AuthLogic

# ============================================================================
# MODELOS PYDANTIC (Validación de datos)
# ============================================================================

class LoginRequest(BaseModel):
    """Request para login"""
    id_empleado: str = Field(..., min_length=1, max_length=10, description="ID del empleado (10 dígitos)")
    password: str = Field(..., min_length=1, description="Contraseña")
    
    class Config:
        json_schema_extra = {
            "example": {
                "id_empleado": "0000000001",
                "password": "admin123"
            }
        }

class LoginResponse(BaseModel):
    """Response del login exitoso"""
    success: bool
    message: str
    usuario: Optional[dict] = None
    intentos: int = 0

class RegistroRequest(BaseModel):
    """Request para registro de usuario"""
    id_empleado: str = Field(..., min_length=10, max_length=10, description="ID Empleado (10 dígitos)")
    nombre: str = Field(..., min_length=3, max_length=100, description="Nombre completo")
    puesto: str = Field(..., min_length=2, max_length=50, description="Puesto laboral")
    rango: str = Field(..., description="Rango/Categoría del empleado")
    correo_institucional: Optional[str] = None
    password: str = Field(..., min_length=4, description="Contraseña (mínimo 4 caracteres)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "id_empleado": "1234567890",
                "nombre": "Juan Pérez García",
                "puesto": "Soldador",
                "rango": "Soldador",
                "correo_institucional": "juan.perez@andamiostorres.com",
                "password": "miPassword123"
            }
        }

class RegistroResponse(BaseModel):
    """Response del registro exitoso"""
    success: bool
    message: str
    token: Optional[str] = None
    usuario: Optional[dict] = None

class ErrorResponse(BaseModel):
    """Response de error"""
    success: bool = False
    message: str
    detail: Optional[str] = None

# ============================================================================
# APLICACIÓN FASTAPI
# ============================================================================

app = FastAPI(
    title="Andamios Torres API",
    description="API para autenticación y gestión de datos de producción",
    version="1.0.0"
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción, especificar orígenes exactos
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Instancia de lógica de autenticación
auth = AuthLogic()

# ============================================================================
# ENDPOINTS
# ============================================================================

@app.get("/", tags=["Info"])
async def root():
    """Información de la API"""
    return {
        "nombre": "Andamios Torres API",
        "version": "1.0.0",
        "estado": "online",
        "documentacion": "/docs",
        "endpoints": {
            "login": "POST /api/v1/login",
            "registro": "POST /api/v1/registro",
            "health": "GET /api/v1/health"
        }
    }

@app.get("/api/v1/health", tags=["Health"])
async def health_check():
    """Verificar estado de la API"""
    return {"status": "healthy", "message": "API funcionando correctamente"}

@app.post("/api/v1/login", response_model=LoginResponse, tags=["Autenticación"])
async def login(datos: LoginRequest):
    """
    Endpoint de Login
    
    - Valida credenciales del usuario
    - Retorna datos del usuario si es exitoso
    - Controla intentos fallidos (máximo 3)
    
    **Respuesta exitosa (200):**
    - `success`: true
    - `usuario`: Datos del usuario autenticado
    - `message`: Mensaje de bienvenida
    
    **Respuesta de error (401):**
    - Contraseña incorrecta o usuario no encontrado
    - `intentos`: Número de intentos fallidos
    """
    
    resultado = auth.login(datos.id_empleado, datos.password)
    
    if resultado['success']:
        return LoginResponse(
            success=True,
            message=resultado['message'],
            usuario=resultado['user'],
            intentos=0
        )
    
    if resultado['bloqueado']:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=resultado['message']
        )
    
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=resultado['message']
    )

@app.post("/api/v1/registro", response_model=RegistroResponse, tags=["Autenticación"])
async def registro(datos: RegistroRequest):
    """
    Endpoint de Registro de Usuario
    
    - Valida que el ID no exista
    - Crea un nuevo usuario
    - Genera token de verificación (válido por 24 horas)
    
    **Validaciones:**
    - ID: 10 dígitos
    - Nombre: 3-100 caracteres
    - Contraseña: mínimo 4 caracteres
    
    **Respuesta exitosa (200):**
    - `success`: true
    - `token`: Token de verificación
    - `usuario`: Datos del usuario creado
    
    **Respuesta de error (400):**
    - ID ya registrado o datos inválidos
    """
    
    resultado = auth.registrar_usuario(
        id_empleado=datos.id_empleado,
        nombre=datos.nombre,
        puesto=datos.puesto,
        rango=datos.rango,
        password=datos.password,
        correo=datos.correo_institucional
    )
    
    if resultado['success']:
        return RegistroResponse(
            success=True,
            message=resultado['message'],
            token=resultado['token'],
            usuario=resultado['user']
        )
    
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail=resultado['message']
    )

# ============================================================================
# MANEJO DE ERRORES
# ============================================================================

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Manejador personalizado de excepciones HTTP"""
    return {
        "success": False,
        "message": "Error en la solicitud",
        "detail": exc.detail,
        "status_code": exc.status_code
    }

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Manejador de excepciones generales"""
    return {
        "success": False,
        "message": "Error interno del servidor",
        "detail": str(exc)
    }

# ============================================================================
# EJECUCIÓN
# ============================================================================

if __name__ == "__main__":
    print("🚀 Iniciando API de Andamios Torres...")
    print("📍 URL: http://localhost:8000")
    print("📚 Documentación: http://localhost:8000/docs")
    print("🔄 Swagger UI: http://localhost:8000/docs")
    print("⚡ ReDoc: http://localhost:8000/redoc")
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,  # Auto-reload cuando cambies el código
        log_level="info"
    )
