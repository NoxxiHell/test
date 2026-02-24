# ============================================================================
# MÓDULO: Lógica de Autenticación (Operaciones de Base de Datos)
# ============================================================================

import mysql.connector
import hashlib
import uuid
from datetime import datetime, timedelta

class AuthLogic:
    """Contiene toda la lógica de autenticación sin interfaz gráfica"""
    
    def __init__(self, host='127.0.0.1', port=3306, user='root', password='', database='andamios_torres'):
        self.host = host
        self.port = port
        self.user = user
        self.password = password
        self.database = database
    
    def obtener_conexion(self):
        """Obtiene conexión a la base de datos"""
        try:
            return mysql.connector.connect(
                host=self.host,
                port=self.port,
                user=self.user,
                password=self.password,
                database=self.database
            )
        except Exception as e:
            return None, str(e)
    
    def login(self, id_empleado: str, password: str) -> dict:
        """
        Valida credenciales de login
        
        Returns:
            dict: {
                'success': bool,
                'user': dict (datos del usuario),
                'message': str,
                'intentos': int,
                'bloqueado': bool
            }
        """
        conn = self.obtener_conexion()
        if isinstance(conn, tuple):
            return {
                'success': False,
                'message': f'Error de conexión: {conn[1]}',
                'user': None,
                'intentos': 0,
                'bloqueado': False
            }
        
        cursor = conn.cursor(dictionary=True)
        pw_hash = hashlib.sha256(password.encode()).hexdigest()
        
        try:
            cursor.execute("SELECT * FROM usuarios WHERE id_empleado = %s", (id_empleado,))
            user = cursor.fetchone()
            
            if not user:
                return {
                    'success': False,
                    'message': 'Usuario no encontrado',
                    'user': None,
                    'intentos': 0,
                    'bloqueado': False
                }
            
            # Verificar si está bloqueado
            if user['estatus'] == 'Bloqueado':
                return {
                    'success': False,
                    'message': 'Cuenta bloqueada por seguridad',
                    'user': None,
                    'intentos': user['intentos_fallidos'],
                    'bloqueado': True
                }
            
            # Verificar contraseña
            if user['password_hash'] == pw_hash:
                # Login exitoso
                cursor.execute(
                    "UPDATE usuarios SET intentos_fallidos = 0 WHERE id_empleado = %s",
                    (id_empleado,)
                )
                conn.commit()
                
                return {
                    'success': True,
                    'message': f'Bienvenido/a {user["nombre"]}',
                    'user': user,
                    'intentos': 0,
                    'bloqueado': False
                }
            else:
                # Contraseña incorrecta
                intentos = user['intentos_fallidos'] + 1
                
                if intentos >= 3:
                    cursor.execute(
                        "UPDATE usuarios SET estatus = 'Bloqueado', intentos_fallidos = %s WHERE id_empleado = %s",
                        (intentos, id_empleado)
                    )
                    conn.commit()
                    
                    return {
                        'success': False,
                        'message': '3 intentos fallidos. Cuenta bloqueada.',
                        'user': None,
                        'intentos': intentos,
                        'bloqueado': True
                    }
                else:
                    cursor.execute(
                        "UPDATE usuarios SET intentos_fallidos = %s WHERE id_empleado = %s",
                        (intentos, id_empleado)
                    )
                    conn.commit()
                    
                    return {
                        'success': False,
                        'message': f'Contraseña incorrecta. Intento {intentos} de 3',
                        'user': None,
                        'intentos': intentos,
                        'bloqueado': False
                    }
        
        finally:
            conn.close()
    
    def registrar_usuario(self, id_empleado: str, nombre: str, puesto: str, 
                         rango: str, password: str, correo: str = None) -> dict:
        """
        Registra un nuevo usuario
        
        Returns:
            dict: {
                'success': bool,
                'message': str,
                'token': str (token de verificación),
                'user': dict
            }
        """
        conn = self.obtener_conexion()
        if isinstance(conn, tuple):
            return {
                'success': False,
                'message': f'Error de conexión: {conn[1]}',
                'token': None,
                'user': None
            }
        
        cursor = conn.cursor()
        
        try:
            # Verificar que el ID no exista
            cursor.execute("SELECT id_empleado FROM usuarios WHERE id_empleado = %s", (id_empleado,))
            if cursor.fetchone():
                return {
                    'success': False,
                    'message': f'El ID {id_empleado} ya está registrado',
                    'token': None,
                    'user': None
                }
            
            # Crear token y hashear contraseña
            token = str(uuid.uuid4())[:8].upper()
            pw_hash = hashlib.sha256(password.encode()).hexdigest()
            expira = datetime.now() + timedelta(hours=24)
            
            # Insertار usuario
            cursor.execute(
                """INSERT INTO usuarios 
                   (id_empleado, nombre, puesto, rango, password_hash, correo_institucional) 
                   VALUES (%s, %s, %s, %s, %s, %s)""",
                (id_empleado, nombre, puesto, rango, pw_hash, correo)
            )
            
            # Insertar token
            cursor.execute(
                """INSERT INTO tokens_registro 
                   (id_empleado, token_valor, expiracion) 
                   VALUES (%s, %s, %s)""",
                (id_empleado, token, expira)
            )
            
            conn.commit()
            
            return {
                'success': True,
                'message': 'Usuario creado exitosamente',
                'token': token,
                'user': {
                    'id_empleado': id_empleado,
                    'nombre': nombre,
                    'puesto': puesto,
                    'rango': rango
                }
            }
        
        except Exception as e:
            return {
                'success': False,
                'message': f'Error al registrar: {str(e)}',
                'token': None,
                'user': None
            }
        
        finally:
            conn.close()
