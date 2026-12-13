import os
import logging
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash
from dotenv import load_dotenv
from modelo.dao.usuario_dao import UsuarioDAO
from modelo.dao.producto_dao import ProductoDAO

load_dotenv()
logging.basicConfig(level=logging.ERROR, format="%(asctime)s [%(levelname)s] %(message)s")

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "clave_respaldo_desarrollo")
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

usuario_dao = UsuarioDAO()
producto_dao = ProductoDAO()


def login_required(f):
    @wraps(f)
    def decorada(*args, **kwargs):
        if "nickname" not in session:
            flash("Debes iniciar sesión para acceder a esta sección.", "warning")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorada


def validar_datos_producto(clave, descripcion, unidad, precio_str, existencia_str):
    if not clave or len(clave) > 6:
        return "La clave es obligatoria y debe tener máximo 6 caracteres.", None, None
    if not descripcion or len(descripcion) > 80:
        return "La descripción es obligatoria y debe tener máximo 80 caracteres.", None, None
    if not unidad or len(unidad) > 10:
        return "La unidad es obligatoria y debe tener máximo 10 caracteres.", None, None

    try:
        precio = float(precio_str)
        if precio < 0:
            return "El precio no puede ser negativo.", None, None
    except (ValueError, TypeError):
        return "El precio debe ser un valor numérico válido.", None, None

    try:
        existencia = int(existencia_str)
        if existencia < 0:
            return "La existencia no puede ser negativa.", None, None
    except (ValueError, TypeError):
        return "La existencia debe ser un número entero válido.", None, None

    return None, precio, existencia


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/servicios")
def servicios():
    return render_template("servicios.html")


@app.route("/contactos")
def contactos():
    return render_template("contactos.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if "nickname" in session:
        return redirect(url_for("productos"))

    if request.method == "POST":
        nickname = request.form.get("nickname", "").strip()
        password = request.form.get("password", "").strip()

        try:
            # Nota de alcance académico: la contraseña se valida sin cifrar contra mantenimiento.usuario
            usuario = usuario_dao.validar(nickname, password)
        except Exception:
            logging.exception("Error de base de datos durante el inicio de sesión")
            return render_template("errorbd.html", detalle="Error interno de conexión con el servidor."), 500

        if usuario:
            session["nickname"] = usuario["nickname"]
            session["nombre"] = usuario["nombre"]
            flash(f"Bienvenido, {usuario['nombre']}.", "success")
            return redirect(url_for("productos"))

        flash("Usuario o contraseña incorrectos.", "danger")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("Has cerrado sesión correctamente.", "info")
    return redirect(url_for("login"))


@app.route("/productos")
@login_required
def productos():
    clave_busqueda = request.args.get("clave", "").strip()
    try:
        if clave_busqueda:
            producto = producto_dao.buscar(clave_busqueda)
            lista = [producto] if producto else []
        else:
            lista = producto_dao.consultar()
        return render_template("productos.html", productos=lista, clave_busqueda=clave_busqueda)
    except Exception:
        logging.exception("Error de base de datos al consultar productos")
        return render_template("errorbd.html", detalle="No fue posible obtener el listado de productos."), 500


@app.route("/productos/nuevo", methods=["GET", "POST"])
@login_required
def nuevo_producto():
    if request.method == "POST":
        clave = request.form.get("clave", "").strip()
        descripcion = request.form.get("descripcion", "").strip()
        unidad = request.form.get("unidad", "").strip()
        precio_str = request.form.get("precio", "").strip()
        existencia_str = request.form.get("existencia", "").strip()

        error, precio, existencia = validar_datos_producto(
            clave, descripcion, unidad, precio_str, existencia_str
        )
        producto_temp = {
            "clave": clave,
            "descripcion": descripcion,
            "unidad": unidad,
            "precio": precio if precio is not None else 0.0,
            "existencia": existencia if existencia is not None else 0,
        }

        if error:
            flash(error, "danger")
            return render_template("producto_form.html", modo="nuevo", producto=producto_temp)

        try:
            aviso = producto_dao.insertar(clave, descripcion, unidad, precio, existencia)
            categoria = "danger" if aviso.lower().startswith("error") else "success"
            flash(aviso, categoria)
            if categoria == "danger":
                return render_template("producto_form.html", modo="nuevo", producto=producto_temp)
            return redirect(url_for("productos"))
        except Exception:
            logging.exception("Error al insertar producto")
            flash("Ocurrió un error interno al guardar el producto.", "danger")
            return render_template("producto_form.html", modo="nuevo", producto=producto_temp)

    return render_template("producto_form.html", modo="nuevo", producto=None)


@app.route("/productos/editar/<clave>", methods=["GET", "POST"])
@login_required
def editar_producto(clave):
    try:
        producto_actual = producto_dao.buscar(clave)
    except Exception:
        logging.exception("Error al buscar producto para edición")
        return render_template("errorbd.html", detalle="No fue posible cargar el producto solicitado."), 500

    if not producto_actual:
        flash(f"No existe ningún producto con la clave '{clave}'.", "danger")
        return redirect(url_for("productos"))

    if request.method == "POST":
        descripcion = request.form.get("descripcion", "").strip()
        unidad = request.form.get("unidad", "").strip()
        precio_str = request.form.get("precio", "").strip()
        existencia_str = request.form.get("existencia", "").strip()

        error, precio, existencia = validar_datos_producto(
            producto_actual["clave"], descripcion, unidad, precio_str, existencia_str
        )
        producto_editado = {
            "clave": producto_actual["clave"],
            "descripcion": descripcion,
            "unidad": unidad,
            "precio": precio if precio is not None else producto_actual["precio"],
            "existencia": existencia if existencia is not None else producto_actual["existencia"],
        }

        if error:
            flash(error, "danger")
            return render_template("producto_form.html", modo="editar", producto=producto_editado)

        try:
            aviso = producto_dao.modificar(
                producto_actual["clave"], descripcion, unidad, precio, existencia
            )
            categoria = "danger" if aviso.lower().startswith("error") else "success"
            flash(aviso, categoria)
            return redirect(url_for("productos"))
        except Exception:
            logging.exception("Error al modificar producto")
            flash("Ocurrió un error interno al actualizar el producto.", "danger")
            return render_template("producto_form.html", modo="editar", producto=producto_editado)

    return render_template("producto_form.html", modo="editar", producto=producto_actual)


@app.route("/productos/eliminar/<clave>", methods=["POST"])
@login_required
def eliminar_producto(clave):
    try:
        aviso = producto_dao.eliminar(clave)
        categoria = "danger" if aviso.lower().startswith("error") else "success"
        flash(aviso, categoria)
    except Exception:
        logging.exception("Error al eliminar producto")
        flash("Ocurrió un error interno al eliminar el producto.", "danger")
    return redirect(url_for("productos"))


if __name__ == "__main__":
    debug_activo = os.getenv("FLASK_DEBUG", "False").lower() == "true"
    app.run(debug=debug_activo)