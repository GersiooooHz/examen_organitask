from flask_app import app, bcrypt
from flask import render_template,redirect,request,session,flash
from flask_app.models.usuario import Usuario

@app.route("/")
def index():
    
    return render_template("index.html")

@app.route("/registrar", methods=["POST"])
def registrar():
    errores = Usuario.validar_usuario(request.form)

    if errores:
        for error in errores:
            flash(error, "registro")
        return redirect("/")

    password_hash = bcrypt.generate_password_hash(
        request.form.get("password", "")
    ).decode("utf-8")

    datos = {
        "nombre": request.form.get("nombre", "").strip(),
        "apellido": request.form.get("apellido", "").strip(),
        "email": request.form.get("email", "").strip().lower(),
        "password": password_hash
    }

    usuario_id = Usuario.save(datos)

    if not usuario_id:
        flash("No fue posible completar el registro.", "registro")
        return redirect("/")

    session["usuario_id"] = usuario_id
    return redirect("/exito")

@app.route("/login", methods=["POST"])
def login():
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    if not email:
        flash("El correo electrónico es obligatorio.", "login")

    if not password:
        flash("La contraseña es obligatoria.", "login")

    if not email or not password:
        return redirect("/")

    usuario = Usuario.get_by_email(email)

    if not usuario or not bcrypt.check_password_hash(usuario.password, password):
        flash("El correo o la contraseña son incorrectos.", "login")
        return redirect("/")

    session["usuario_id"] = usuario.id
    return redirect("/exito")

@app.route("/exito")
def exito():
    if "usuario_id" not in session:
        flash("Debes iniciar sesión para acceder.", "login")
        return redirect("/")

    usuario = Usuario.get_by_id(session["usuario_id"])

    if not usuario:
        session.clear()
        flash("La sesión ya no es válida.", "login")
        return redirect("/")

    return redirect("/dashboard")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")
