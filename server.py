import os
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash
from dotenv import load_dotenv
from modelo.dao.usuario_dao import UsuarioDAO

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "clave_respaldo_desarrollo")

usuario_dao = UsuarioDAO()


def login_required(f):
    @wraps(f)
    def decorada(*args, **kwargs):
        if "nickname" not in session:
            flash("Debes iniciar sesión para acceder a esta sección.", "warning")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorada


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
    if request.method == "POST":
        nickname = request.form.get("nickname", "").strip()
        password = request.form.get("password", "").strip()

        try:
            usuario = usuario_dao.validar(nickname, password)
        except Exception as e:
            print("ERROR LOGIN:", repr(e))
            return render_template("errorbd.html", detalle=str(e)), 500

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
    return render_template("productos.html")


if __name__== "__main__":
    app.run(debug=True)