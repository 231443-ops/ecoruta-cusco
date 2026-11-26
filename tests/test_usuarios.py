import unittest

from ecoruta.db import conectar
from ecoruta.usuarios import ErrorValidacion, registrar

VALIDO = {"nombre": "Ana Quispe", "correo": "ana@example.com", "clave": "segura123"}


class RegistroUsuarioTest(unittest.TestCase):
    def setUp(self):
        self.con = conectar(":memory:")

    def tearDown(self):
        self.con.close()

    def test_registro_correcto(self):
        self.assertEqual(registrar(self.con, VALIDO)["id"], 1)

    def test_no_guarda_clave_en_texto_plano(self):
        registrar(self.con, VALIDO)
        fila = self.con.execute("SELECT clave_hash FROM usuario").fetchone()
        self.assertNotIn("segura123", fila["clave_hash"])

    def test_correo_duplicado(self):
        registrar(self.con, VALIDO)
        with self.assertRaises(ErrorValidacion):
            registrar(self.con, {**VALIDO, "correo": "ANA@example.com"})

    def test_correo_invalido(self):
        with self.assertRaises(ErrorValidacion):
            registrar(self.con, {**VALIDO, "correo": "ana"})

    def test_clave_corta(self):
        with self.assertRaises(ErrorValidacion):
            registrar(self.con, {**VALIDO, "clave": "123"})

    def test_nombre_vacio(self):
        with self.assertRaises(ErrorValidacion):
            registrar(self.con, {**VALIDO, "nombre": "  "})
