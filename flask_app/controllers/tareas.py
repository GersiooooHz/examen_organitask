from flask import flash, redirect, render_template, request, session

from flask_app import app
from flask_app.models.tarea import Tarea
from flask_app.models.usuario import Usuario


def usuario_autenticado():
    if "usuario_id" not in session:
        flash("Debes iniciar sesión para acceder.", "login")
        return False
    return True


@app.route("/dashboard")
def dashboard():
    if not usuario_autenticado():
        return redirect("/")

    usuario = Usuario.get_by_id(session["usuario_id"])
    if not usuario:
        session.clear()
        flash("La sesión ya no es válida.", "login")
        return redirect("/")

    return render_template(
        "dashboard.html",
        usuario=usuario,
        tareas_pendientes=Tarea.get_pendientes_by_usuario(usuario.id),
        tareas_completadas=Tarea.get_completadas_by_usuario(usuario.id),
    )


@app.route("/eventos")
def eventos_compatibilidad():
    return redirect("/dashboard")


@app.route("/nueva")
def nueva_tarea():
    if not usuario_autenticado():
        return redirect("/")

    return render_template("nueva_tarea.html")


@app.route("/nueva/crear", methods=["POST"])
def crear_tarea():
    if not usuario_autenticado():
        return redirect("/")

    errores = Tarea.validar_tarea(request.form)
    if errores:
        for error in errores:
            flash(error, "tarea")
        return redirect("/nueva")

    datos = {
        "tarea": request.form.get("tarea", "").strip(),
        "fecha_entrega": request.form.get("fecha_entrega", "").strip(),
        "descripcion": request.form.get("descripcion", "").strip(),
        "tarea_usuario_id": session["usuario_id"],
    }
    tarea_id = Tarea.save(datos)

    if not tarea_id:
        flash("No fue posible crear la tarea.", "tarea")
        return redirect("/nueva")

    flash("La tarea fue creada correctamente.", "tarea_exito")
    return redirect(f"/ver/{tarea_id}")


@app.route("/ver/<int:id>")
def ver_tarea(id):
    if not usuario_autenticado():
        return redirect("/")

    tarea = Tarea.get_by_id_and_usuario(id, session["usuario_id"])
    if not tarea:
        flash("La tarea solicitada no existe o no tienes permiso para verla.", "tarea_exito")
        return redirect("/dashboard")

    return render_template("detalle_tarea.html", tarea=tarea)


@app.route("/editar/<int:id>")
def editar_tarea(id):
    if not usuario_autenticado():
        return redirect("/")

    tarea = Tarea.get_by_id_and_usuario(id, session["usuario_id"])
    if not tarea:
        flash(
            "La tarea solicitada no existe o no tienes permiso para editarla.",
            "tarea_exito",
        )
        return redirect("/dashboard")
    if tarea.estado_entrega:
        flash("Una tarea completada no puede editarse.", "tarea_exito")
        return redirect(f"/ver/{id}")

    return render_template("editar_tarea.html", tarea=tarea)


@app.route("/editar/<int:id>/guardar", methods=["POST"])
def guardar_tarea(id):
    if not usuario_autenticado():
        return redirect("/")

    tarea = Tarea.get_by_id_and_usuario(id, session["usuario_id"])
    if not tarea:
        flash(
            "La tarea solicitada no existe o no tienes permiso para editarla.",
            "tarea_exito",
        )
        return redirect("/dashboard")
    if tarea.estado_entrega:
        flash("Una tarea completada no puede editarse.", "tarea_exito")
        return redirect(f"/ver/{id}")

    errores = Tarea.validar_tarea(request.form)
    if errores:
        for error in errores:
            flash(error, "tarea")
        return redirect(f"/editar/{id}")

    datos = {
        "id": id,
        "tarea": request.form.get("tarea", "").strip(),
        "fecha_entrega": request.form.get("fecha_entrega", "").strip(),
        "descripcion": request.form.get("descripcion", "").strip(),
        "tarea_usuario_id": session["usuario_id"],
    }
    if not Tarea.update(datos):
        flash("No fue posible actualizar la tarea.", "tarea_exito")
        return redirect(f"/editar/{id}")

    flash("La tarea fue actualizada correctamente.", "tarea_exito")
    return redirect(f"/ver/{id}")


@app.route("/tareas/<int:id>/completar", methods=["POST"])
def completar_tarea(id):
    if not usuario_autenticado():
        return redirect("/")

    tarea = Tarea.get_by_id_and_usuario(id, session["usuario_id"])
    if not tarea:
        flash(
            "La tarea solicitada no existe o no tienes permiso para completarla.",
            "tarea_exito",
        )
        return redirect("/dashboard")
    if tarea.estado_entrega:
        flash("La tarea ya estaba completada.", "tarea_exito")
        return redirect("/dashboard")

    if not Tarea.completar(id, session["usuario_id"]):
        flash("No fue posible completar la tarea.", "tarea_exito")
        return redirect("/dashboard")

    flash("La tarea fue completada correctamente.", "tarea_exito")
    return redirect("/dashboard")


@app.route("/tareas/<int:id>/eliminar", methods=["POST"])
def eliminar_tarea(id):
    if not usuario_autenticado():
        return redirect("/")

    tarea = Tarea.get_by_id_and_usuario(id, session["usuario_id"])
    if not tarea:
        flash(
            "La tarea solicitada no existe o no tienes permiso para eliminarla.",
            "tarea_exito",
        )
        return redirect("/dashboard")
    if tarea.estado_entrega:
        flash("Una tarea completada no puede eliminarse.", "tarea_exito")
        return redirect("/dashboard")

    if not Tarea.delete(id, session["usuario_id"]):
        flash("No fue posible eliminar la tarea.", "tarea_exito")
        return redirect("/dashboard")

    flash("La tarea fue eliminada correctamente.", "tarea_exito")
    return redirect("/dashboard")
