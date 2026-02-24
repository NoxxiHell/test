# ============================================================================
# MÓDULO: Lógica de Autenticación — Modelo USUARIOS
# Tablas: Usuario, Datos_Usuario, Rol_Usuario, Token, Bitacora_Sesion
# ============================================================================

import mysql.connector
import hashlib
import random
from datetime import datetime


class AuthLogic:

    def __init__(self, host='192.168.137.50', port=3306, user='david', password='1234', database='andamios_torres'):
        self.host = host
        self.port = port
        self.user = user
        self.password = password
        self.database = database

    # ------------------------------------------------------------------
    # CONEXIÓN
    # ------------------------------------------------------------------

    def obtener_conexion(self):
        try:
            return mysql.connector.connect(
                host=self.host,
                port=self.port,
                user=self.user,
                password=self.password,
                database=self.database
            )
        except Exception:
            return None

    # ------------------------------------------------------------------
    # LOGIN
    # ------------------------------------------------------------------

    def login(self, nombre_usuario: str, password: str) -> dict:
        conn = self.obtener_conexion()
        if conn is None:
            return {'success': False, 'message': 'No se pudo conectar a la base de datos',
                    'user': None, 'intentos': 0, 'bloqueado': False}

        cursor = conn.cursor(dictionary=True)
        pw_hash = hashlib.sha256(password.encode()).hexdigest()

        try:
            cursor.execute("SELECT * FROM Usuario WHERE nombre_usuario = %s", (nombre_usuario,))
            usuario = cursor.fetchone()

            if not usuario:
                return {'success': False, 'message': 'Usuario no encontrado',
                        'user': None, 'intentos': 0, 'bloqueado': False}

            if usuario['estado_cuenta'] == 'B':
                return {'success': False, 'message': 'Cuenta bloqueada por seguridad',
                        'user': None, 'intentos': 0, 'bloqueado': True}

            cursor.execute(
                """
                SELECT COUNT(*) AS fallos FROM Bitacora_Sesion
                WHERE Usuario_idUsuario = %s AND estado = 'F'
                  AND idBitacora_Sesion > COALESCE(
                        (SELECT MAX(idBitacora_Sesion) FROM Bitacora_Sesion
                         WHERE Usuario_idUsuario = %s AND estado = 'A'), 0)
                """,
                (usuario['idUsuario'], usuario['idUsuario'])
            )
            intentos_fallidos = cursor.fetchone()['fallos']

            if usuario['contraseña_hash'] == pw_hash:
                cursor.execute(
                    "INSERT INTO Bitacora_Sesion (Usuario_idUsuario, estado, ultima_actividad) VALUES (%s, 'A', %s)",
                    (usuario['idUsuario'], datetime.now())
                )
                conn.commit()

                cursor.execute(
                    """
                    SELECT du.nombre, du.apellido_paterno, du.apellido_materno,
                           du.clave_usuarioAPT, ru.nombre_rol
                    FROM Datos_Usuario du
                    LEFT JOIN Rol_Usuario ru ON du.idRolUsuario = ru.idRolUsuario
                    WHERE du.idUsuario = %s
                    """,
                    (usuario['idUsuario'],)
                )
                datos = cursor.fetchone() or {}
                nombre_completo = (
                    f"{datos.get('nombre', '')} "
                    f"{datos.get('apellido_paterno', '')} "
                    f"{datos.get('apellido_materno', '')}".strip()
                ) or usuario['nombre_usuario']

                return {
                    'success': True,
                    'message': f'Bienvenido/a {nombre_completo}',
                    'user': {
                        'idUsuario': usuario['idUsuario'],
                        'nombre_usuario': usuario['nombre_usuario'],
                        'nombre': nombre_completo,
                        'rango': datos.get('nombre_rol', 'Sin rol'),
                        'puesto': datos.get('clave_usuarioAPT', '—'),
                        'correo': usuario.get('correo_electronico', ''),
                    },
                    'intentos': 0, 'bloqueado': False
                }
            else:
                cursor.execute(
                    "INSERT INTO Bitacora_Sesion (Usuario_idUsuario, estado, ultima_actividad) VALUES (%s, 'F', %s)",
                    (usuario['idUsuario'], datetime.now())
                )
                nuevos_fallos = intentos_fallidos + 1
                if nuevos_fallos >= 3:
                    cursor.execute(
                        "UPDATE Usuario SET estado_cuenta = 'B' WHERE idUsuario = %s",
                        (usuario['idUsuario'],)
                    )
                    conn.commit()
                    return {'success': False, 'message': '3 intentos fallidos. Cuenta bloqueada.',
                            'user': None, 'intentos': nuevos_fallos, 'bloqueado': True}
                else:
                    conn.commit()
                    return {'success': False,
                            'message': f'Contraseña incorrecta. Intento {nuevos_fallos} de 3',
                            'user': None, 'intentos': nuevos_fallos, 'bloqueado': False}
        finally:
            conn.close()

    # ------------------------------------------------------------------
    # REGISTRO
    # ------------------------------------------------------------------

    def registrar_usuario(self, nombre_usuario: str, correo: str, password: str) -> dict:
        conn = self.obtener_conexion()
        if conn is None:
            return {'success': False, 'message': 'No se pudo conectar a la base de datos',
                    'token': None, 'user': None}

        cursor = conn.cursor(dictionary=True)

        try:
            cursor.execute("SELECT idUsuario FROM Usuario WHERE nombre_usuario = %s", (nombre_usuario,))
            if cursor.fetchone():
                return {'success': False,
                        'message': f'El usuario "{nombre_usuario}" ya está registrado',
                        'token': None, 'user': None}

            pw_hash = hashlib.sha256(password.encode()).hexdigest()

            cursor.execute(
                "INSERT INTO Usuario (nombre_usuario, correo_electronico, contraseña_hash, estado_cuenta) VALUES (%s, %s, %s, 'A')",
                (nombre_usuario, correo if correo else None, pw_hash)
            )
            id_usuario = cursor.lastrowid

            token_valor = random.randint(1000, 9999)
            cursor.execute(
                "INSERT INTO Token (Usuario_idUsuario, token) VALUES (%s, %s)",
                (id_usuario, token_valor)
            )
            conn.commit()

            return {
                'success': True, 'message': 'Usuario creado exitosamente',
                'token': str(token_valor),
                'user': {'idUsuario': id_usuario, 'nombre_usuario': nombre_usuario, 'correo': correo}
            }

        except Exception as e:
            conn.rollback()
            return {'success': False, 'message': f'Error al registrar: {str(e)}',
                    'token': None, 'user': None}
        finally:
            conn.close()

    # ------------------------------------------------------------------
    # RECUPERAR CONTRASEÑA — Paso 1: verificar usuario + correo + token
    # ------------------------------------------------------------------

    def verificar_token(self, nombre_usuario: str, correo: str, token: int) -> dict:
        """
        Verifica los 3 datos de identidad:
          - nombre_usuario  → Usuario.nombre_usuario
          - correo          → Usuario.correo_electronico
          - token           → Token.token (INT 4 dígitos)

        Returns:
            dict: {'success': bool, 'message': str, 'idUsuario': int | None}
        """
        conn = self.obtener_conexion()
        if conn is None:
            return {'success': False, 'message': 'No se pudo conectar a la base de datos',
                    'idUsuario': None}

        cursor = conn.cursor(dictionary=True)

        try:
            # 1. Buscar usuario por nombre_usuario Y correo_electronico
            cursor.execute(
                """
                SELECT idUsuario, estado_cuenta
                FROM Usuario
                WHERE nombre_usuario = %s
                  AND correo_electronico = %s
                """,
                (nombre_usuario, correo)
            )
            usuario = cursor.fetchone()

            if not usuario:
                # Mensaje genérico para no revelar cuál dato falló
                return {'success': False,
                        'message': 'Los datos ingresados no coinciden con ningún usuario',
                        'idUsuario': None}

            if usuario['estado_cuenta'] == 'B':
                return {'success': False,
                        'message': 'Cuenta bloqueada. Contacta al Subdirector General.',
                        'idUsuario': None}

            # 2. Verificar token
            cursor.execute(
                "SELECT idToken FROM Token WHERE Usuario_idUsuario = %s AND token = %s",
                (usuario['idUsuario'], token)
            )
            if not cursor.fetchone():
                return {'success': False, 'message': 'Token incorrecto', 'idUsuario': None}

            return {'success': True, 'message': 'Identidad verificada',
                    'idUsuario': usuario['idUsuario']}

        finally:
            conn.close()

    # ------------------------------------------------------------------
    # RECUPERAR CONTRASEÑA — Paso 2: guardar nueva contraseña
    # ------------------------------------------------------------------

    def cambiar_contrasena(self, id_usuario: int, nueva_password: str) -> dict:
        """
        Guarda la nueva contraseña (SHA-256) y reactiva la cuenta si estaba bloqueada.
        """
        conn = self.obtener_conexion()
        if conn is None:
            return {'success': False, 'message': 'No se pudo conectar a la base de datos'}

        cursor = conn.cursor()

        try:
            pw_hash = hashlib.sha256(nueva_password.encode()).hexdigest()
            cursor.execute(
                "UPDATE Usuario SET contraseña_hash = %s, estado_cuenta = 'A' WHERE idUsuario = %s",
                (pw_hash, id_usuario)
            )
            conn.commit()

            if cursor.rowcount == 0:
                return {'success': False, 'message': 'No se encontró el usuario a actualizar'}

            return {'success': True, 'message': 'Contraseña actualizada correctamente'}

        except Exception as e:
            conn.rollback()
            return {'success': False, 'message': f'Error al actualizar: {str(e)}'}
        finally:
            conn.close()