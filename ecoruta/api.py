import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from .db import conectar
from .usuarios import ErrorValidacion, registrar
from .zonas import registrar_zona

WEB = Path(__file__).resolve().parent.parent / "web"
RUTAS_POST = {"/api/usuarios": registrar, "/api/zonas": registrar_zona}


def crear_servidor(puerto=8000, ruta_db="ecoruta.db"):
    con = conectar(ruta_db)

    class Manejador(BaseHTTPRequestHandler):
        def responder(self, estado, cuerpo, tipo="application/json"):
            datos = cuerpo if isinstance(cuerpo, bytes) else json.dumps(cuerpo, ensure_ascii=False).encode()
            self.send_response(estado)
            self.send_header("Content-Type", tipo + "; charset=utf-8")
            self.send_header("Content-Length", str(len(datos)))
            self.end_headers()
            self.wfile.write(datos)

        def do_GET(self):
            if self.path == "/":
                return self.responder(200, (WEB / "registro.html").read_bytes(), "text/html")
            self.responder(404, {"error": "Ruta no encontrada"})

        def do_POST(self):
            accion = RUTAS_POST.get(self.path)
            if accion is None:
                return self.responder(404, {"error": "Ruta no encontrada"})
            try:
                largo = int(self.headers.get("Content-Length", 0))
                datos = json.loads(self.rfile.read(largo))
                if not isinstance(datos, dict):
                    raise ValueError
            except ValueError:
                return self.responder(400, {"error": "JSON no válido"})
            try:
                self.responder(201, accion(con, datos))
            except ErrorValidacion as e:
                self.responder(400, {"error": str(e)})

    return HTTPServer(("127.0.0.1", puerto), Manejador)


if __name__ == "__main__":
    print("EcoRuta en http://localhost:8000")
    crear_servidor().serve_forever()
