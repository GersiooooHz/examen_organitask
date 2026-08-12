from datetime import date, datetime

from flask_app.config.mysqlconnection import DATABASE, connectToMySQL


class Tarea:

    def __init__(self, data):
        self.id = data["id"]
        self.tarea = data["tarea"]
        self.fecha_entrega = data["fecha_entrega"]
        self.descripcion = data["descripcion"]
        self.fecha_entregada = data["fecha_entregada"]
        self.estado_entrega = data["estado_entrega"]
        self.created_at = data["created_at"]
        self.updated_at = data["updated_at"]
        self.tarea_usuario_id = data["tarea_usuario_id"]

    @classmethod
    def save(cls, datos):
        query = """
            INSERT INTO tareas
                (tarea, fecha_entrega, descripcion, estado_entrega, tarea_usuario_id)
            VALUES
                (%(tarea)s, %(fecha_entrega)s, %(descripcion)s, 0, %(tarea_usuario_id)s);
        """
        return connectToMySQL(DATABASE).query_db(query, datos)

    @classmethod
    def get_pendientes_by_usuario(cls, usuario_id):
        query = """
            SELECT *
            FROM tareas
            WHERE tarea_usuario_id = %(usuario_id)s
              AND estado_entrega = 0
            ORDER BY fecha_entrega ASC;
        """
        resultados = connectToMySQL(DATABASE).query_db(
            query, {"usuario_id": usuario_id}
        )
        if resultados is False:
            return []
        return [cls(resultado) for resultado in resultados]

    @classmethod
    def get_completadas_by_usuario(cls, usuario_id):
        query = """
            SELECT *
            FROM tareas
            WHERE tarea_usuario_id = %(usuario_id)s
              AND estado_entrega = 1
            ORDER BY fecha_entregada DESC, fecha_entrega ASC;
        """
        resultados = connectToMySQL(DATABASE).query_db(
            query, {"usuario_id": usuario_id}
        )
        if resultados is False:
            return []
        return [cls(resultado) for resultado in resultados]

    @classmethod
    def get_by_id_and_usuario(cls, tarea_id, usuario_id):
        query = """
            SELECT *
            FROM tareas
            WHERE id = %(id)s
              AND tarea_usuario_id = %(usuario_id)s
            LIMIT 1;
        """
        resultado = connectToMySQL(DATABASE).query_db(
            query, {"id": tarea_id, "usuario_id": usuario_id}
        )
        if resultado:
            return cls(resultado[0])
        return None

    @classmethod
    def update(cls, datos):
        query = """
            UPDATE tareas
            SET tarea = %(tarea)s,
                fecha_entrega = %(fecha_entrega)s,
                descripcion = %(descripcion)s
            WHERE id = %(id)s
              AND tarea_usuario_id = %(tarea_usuario_id)s
              AND estado_entrega = 0;
        """
        return connectToMySQL(DATABASE).query_db(query, datos)

    @classmethod
    def completar(cls, tarea_id, usuario_id):
        query = """
            UPDATE tareas
            SET estado_entrega = 1,
                fecha_entregada = CURDATE()
            WHERE id = %(id)s
              AND tarea_usuario_id = %(usuario_id)s
              AND estado_entrega = 0;
        """
        datos = {"id": tarea_id, "usuario_id": usuario_id}
        return connectToMySQL(DATABASE).query_db(query, datos)

    @classmethod
    def delete(cls, tarea_id, usuario_id):
        query = """
            DELETE FROM tareas
            WHERE id = %(id)s
              AND tarea_usuario_id = %(usuario_id)s
              AND estado_entrega = 0;
        """
        datos = {"id": tarea_id, "usuario_id": usuario_id}
        return connectToMySQL(DATABASE).query_db(query, datos)

    @staticmethod
    def validar_tarea(datos):
        errores = []
        nombre = datos.get("tarea", "").strip()
        fecha_entrega = datos.get("fecha_entrega", "").strip()
        descripcion = datos.get("descripcion", "").strip()

        if not nombre:
            errores.append("El campo de tarea no puede quedar vacío.")
        elif len(nombre) < 3:
            errores.append("El campo de tarea debe tener al menos 3 caracteres.")

        if not fecha_entrega:
            errores.append("El campo de fecha de entrega no puede quedar vacío.")
        else:
            try:
                fecha = datetime.strptime(fecha_entrega, "%Y-%m-%d").date()
                if fecha < date.today():
                    errores.append("La fecha de entrega no puede estar en el pasado.")
            except ValueError:
                errores.append("La fecha de entrega no tiene un formato válido.")

        if not descripcion:
            errores.append("El campo de descripción no puede quedar vacío.")
        elif len(descripcion) < 3:
            errores.append(
                "El campo de descripción debe tener al menos 3 caracteres."
            )

        return errores
