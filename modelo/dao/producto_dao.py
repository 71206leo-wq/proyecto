from modelo.conexion.conexionbd import ConexionBD


class ProductoDAO:
    def __init__(self):
        self.bd = ConexionBD()

    def _formatear_fila(self, fila):
        if not fila:
            return None
        producto = dict(fila)
        producto["clave"] = producto["clave"].strip() if producto.get("clave") else ""
        producto["unidad"] = producto["unidad"].strip() if producto.get("unidad") else ""

        precio = producto.get("precio")
        if isinstance(precio, str):
            limpio = precio.replace("$", "").replace(",", "").strip()
            producto["precio"] = float(limpio) if limpio else 0.0
        elif precio is not None:
            producto["precio"] = float(precio)
        else:
            producto["precio"] = 0.0
        return producto

    def consultar(self):
        conn = None
        try:
            conn = self.bd.conectar()
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM inventarios.fn_obtener_productos();")
                filas = cur.fetchall()
            return [self._formatear_fila(f) for f in filas]
        finally:
            self.bd.desconectar()

    def buscar(self, clave):
        conn = None
        try:
            conn = self.bd.conectar()
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM inventarios.fn_obtener_producto_por_clave(%s);", (clave.strip(),))
                fila = cur.fetchone()
            return self._formatear_fila(fila)
        finally:
            self.bd.desconectar()

    def insertar(self, clave, descripcion, unidad, precio, existencia):
        conn = None
        try:
            conn = self.bd.conectar()
            self.bd.avisos.clear()
            with conn.cursor() as cur:
                cur.execute(
                    "CALL inventarios.sp_insertar_producto(%s, %s, %s, %s::numeric::money, %s);",
                    (clave.strip(), descripcion.strip(), unidad.strip(), float(precio), int(existencia))
                )
            self.bd.confirmar()
            return self.bd.avisos[-1] if self.bd.avisos else "Operación ejecutada."
        except Exception:
            self.bd.deshacer()
            raise
        finally:
            self.bd.desconectar()

    def modificar(self, clave, descripcion, unidad, precio, existencia):
        conn = None
        try:
            conn = self.bd.conectar()
            self.bd.avisos.clear()
            with conn.cursor() as cur:
                cur.execute(
                    "CALL inventarios.sp_modificar_producto(%s, %s, %s, %s::numeric::money, %s);",
                    (clave.strip(), descripcion.strip(), unidad.strip(), float(precio), int(existencia))
                )
            self.bd.confirmar()
            return self.bd.avisos[-1] if self.bd.avisos else "Operación ejecutada."
        except Exception:
            self.bd.deshacer()
            raise
        finally:
            self.bd.desconectar()

    def eliminar(self, clave):
        conn = None
        try:
            conn = self.bd.conectar()
            self.bd.avisos.clear()
            with conn.cursor() as cur:
                cur.execute("CALL inventarios.sp_eliminar_producto(%s);", (clave.strip(),))
            self.bd.confirmar()
            return self.bd.avisos[-1] if self.bd.avisos else "Operación ejecutada."
        except Exception:
            self.bd.deshacer()
            raise
        finally:
            self.bd.desconectar()