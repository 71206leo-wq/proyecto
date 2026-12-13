from modelo.conexion.conexionbd import ConexionBD


class UsuarioDAO:
    def __init__(self):
        self.bd = ConexionBD()

    def validar(self, nickname, password):
        conn = None
        try:
            conn = self.bd.obtener_conexion()
            if conn is None:
                raise RuntimeError("No se pudo establecer conexión con la base de datos.")
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM mantenimiento.fn_validar_usuario(%s, %s);",
                    (nickname, password),
                )
                fila = cur.fetchone()
            if fila:
                return {
                    "nickname": fila["nickname"],
                    "nombre": fila["nombre"],
                }
            return None
        finally:
            self.bd.desconectar()