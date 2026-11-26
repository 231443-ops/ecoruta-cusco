import sqlite3

ESQUEMA = """
CREATE TABLE IF NOT EXISTS usuario (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre        TEXT NOT NULL,
    correo        TEXT NOT NULL UNIQUE,
    clave_hash    TEXT NOT NULL,
    rol           TEXT NOT NULL DEFAULT 'ciudadano'
);
"""


def conectar(ruta="ecoruta.db"):
    con = sqlite3.connect(ruta)
    con.row_factory = sqlite3.Row
    con.executescript(ESQUEMA)
    return con
