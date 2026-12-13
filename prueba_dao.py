from modelo.dao.producto_dao import ProductoDAO


def main():
    dao = ProductoDAO()
    
    try:
        dao.eliminar("PRD999")
    except Exception:
        pass

    print("1. Consultando productos iniciales:")
    for p in dao.consultar():
        print(f"   {p['clave']} | {p['descripcion']} | {p['unidad']} | ${p['precio']:.2f} | {p['existencia']}")
    print("   Conexión cerrada:", dao.bd.conexion.closed if dao.bd.conexion else True)

    print("\n2. Insertando producto de prueba (PRD999):")
    msg = dao.insertar("PRD999", "Teclado Mecánico USB", "PIEZA", 850.50, 15)
    print("   Aviso BD:", msg)
    print("   Conexión cerrada:", dao.bd.conexion.closed if dao.bd.conexion else True)
    
    print("\n3. Probando inserción inválida (campo vacío):")
    try:
        msg_err = dao.insertar("PRD998", "", "PIEZA", 100.00, 5)
        print("  Aviso BD:", msg_err)
    except Exception as e:
        print("  Rechazado correctamente por BD:", e)
    print("  Conexión cerrada:", dao.bd.conexion.closed if dao.bd.conexion else True)

    print("\n4. Modificando producto PRD999:")
    msg_mod = dao.modificar("PRD999", "Teclado Mecánico RGB", "CAJA", 920.00, 10)
    print("   Aviso BD:", msg_mod)
    print("   Conexión cerrada:", dao.bd.conexion.closed if dao.bd.conexion else True)

    print("\n5. Buscando producto PRD999:")
    encontrado = dao.buscar("PRD999")
    print("   Resultado:", encontrado)
    print("   Conexión cerrada:", dao.bd.conexion.closed if dao.bd.conexion else True)

    print("\n6. Eliminando producto PRD999:")
    msg_del = dao.eliminar("PRD999")
    print("   Aviso BD:", msg_del)
    print("   Conexión cerrada:", dao.bd.conexion.closed if dao.bd.conexion else True)


if __name__ == "__main__":
    main()
    