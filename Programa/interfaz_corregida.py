from flask import Flask, request, jsonify
import hashlib
import mysql.connector
import requests

app = Flask(__name__)

def obtener_conexion():
    try:
        return mysql.connector.connect(
            host='127.0.0.1', port=3306,
            user='root', password='', database='andamios_torres'
        )
    except Exception as e:
        return None

@app.route('/login', methods=['POST'])
def api_login():
    data = request.get_json(force=True)
    id_user = data.get("id")
    pw     = data.get("password")

    if not id_user or not pw:
        return jsonify({"success": False, "msg": "Faltan credenciales"}), 400

    conn = obtener_conexion()
    if not conn:
        return jsonify({"success": False, "msg": "Error de conexión a la base"}), 500

    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM usuarios WHERE id_empleado = %s", (id_user,))
    user = cursor.fetchone()

    if not user:
        conn.close()
        return jsonify({"success": False, "msg": "Usuario no encontrado"}), 404

    pw_hash = hashlib.sha256(pw.encode()).hexdigest()
    if user["estatus"] == "Bloqueado":
        status = 403
        result = {"success": False, "msg": "Cuenta bloqueada"}
    elif user["password_hash"] == pw_hash:
        cursor.execute("UPDATE usuarios SET intentos_fallidos = 0 WHERE id_empleado = %s", (id_user,))
        conn.commit()
        status = 200
        result = {
            "success": True,
            "msg": f"Bienvenido {user['nombre']}",
            "rango": user["rango"],
            "puesto": user["puesto"]
        }
    else:
        intentos = user["intentos_fallidos"] + 1
        cursor.execute("UPDATE usuarios SET intentos_fallidos = %s WHERE id_empleado = %s",
                       (intentos, id_user))
        if intentos >= 3:
            cursor.execute("UPDATE usuarios SET estatus = 'Bloqueado' WHERE id_empleado = %s", (id_user,))
            result = {"success": False, "msg": "3 intentos fallidos: cuenta bloqueada"}
        else:
            result = {"success": False, "msg": f"Contraseña incorrecta ({intentos}/3)"}
        conn.commit()
        status = 401

    conn.close()
    return jsonify(result), status

@app.route('/', methods=['GET'])
def index():
    return jsonify({
        "message": "Bienvenido a la API.",
        "endpoints": {
            "/login": "POST - Enviar JSON con 'id' y 'password'"
        }
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

# Ejemplo de uso
url = "http://localhost:5000/login"
payload = {"id": "1234567890", "password": "miContra"}
r = requests.post(url, json=payload)
print(r.status_code, r.json())