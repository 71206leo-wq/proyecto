import os
import psycopg
from psycopg.rows import dict_row
from dotenv import load_dotenv

load_dotenv()


class ConexionBD:
    def __init__(self):
        self.conexion = None
        self.avisos = []

    def _capturar_aviso(self, diag):
        if diag and diag.message_primary:
            self.avisos.append(diag.message_primary)

    def conectar(self):
        self.avisos = []
        self.conexion = psycopg.connect(
            host=os.getenv("DB_HOST", "localhost"),
            port=os.getenv("DB_PORT", "5432"),
            dbname=os.getenv("DB_NAME", "bdempresa"),
            user=os.getenv("DB_USER", "postgres"),
            password=os.getenv("DB_PASSWORD", ""),
            row_factory=dict_row
        )
        self.conexion.add_notice_handler(self._capturar_aviso)
        return self.conexion

    def obtener_conexion(self):
        if self.conexion is None or self.conexion.closed:
            return self.conectar()
        return self.conexion

    def confirmar(self):
        if self.conexion and not self.conexion.closed:
            self.conexion.commit()

    def deshacer(self):
        if self.conexion and not self.conexion.closed:
            self.conexion.rollback()

    def desconectar(self):
        if self.conexion is not None and not self.conexion.closed:
            self.conexion.close()