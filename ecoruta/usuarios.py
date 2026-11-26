import hashlib
import os
import re
import sqlite3

CORREO = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class ErrorValidacion(ValueError):
    pass


def cifrar(clave):
    sal = os.urandom(16)
    resumen = hashlib.pbkdf2_hmac("sha256", clave.encode(), sal, 200_000)
    return sal.hex() + ":" + resumen.hex()


def registrar(con, datos):
    nombre = str(datos.get("nombre", "")).strip()
    correo = str(datos.get("correo", "")).strip().lower()
    clave = str(datos.get("clave", ""))
    if not nombre:
        raise ErrorValidacion("El nombre es obligatorio")
    if not CORREO.match(correo):
        raise ErrorValidacion("Correo no válido")
    if len(clave) < 8:
        raise ErrorValidacion("La clave debe tener al menos 8 caracteres")
    try:
        with con:
            cur = con.execute(
                "INSERT INTO usuario (nombre, correo, clave_hash) VALUES (?, ?, ?)",
                (nombre, correo, cifrar(clave)),
            )
    except sqlite3.IntegrityError:
        raise ErrorValidacion("El correo ya está registrado") from None
    return {"id": cur.lastrowid, "nombre": nombre, "correo": correo, "rol": "ciudadano"}
