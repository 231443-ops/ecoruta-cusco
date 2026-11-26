import sqlite3

from .usuarios import ErrorValidacion


def registrar_zona(con, datos):
    nombre = str(datos.get("nombre", "")).strip()
    distrito = str(datos.get("distrito", "")).strip()
    if not nombre or not distrito:
        raise ErrorValidacion("Nombre y distrito son obligatorios")
    try:
        with con:
            cur = con.execute(
                "INSERT INTO zona (nombre, distrito) VALUES (?, ?)", (nombre, distrito)
            )
    except sqlite3.IntegrityError:
        raise ErrorValidacion("La zona ya existe") from None
    return {"id": cur.lastrowid, "nombre": nombre, "distrito": distrito}
