from flask_app.config.mysqlconnection import DATABASE, connectToMySQL
import re

EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")

class Usuario:

   def __init__( self , data ):
          self.id = data['id']
          self.nombre = data['nombre']
          self.apellido = data['apellido']
          self.email = data['email']
          self.password = data["password"]
          self.created_at = data['created_at']
          self.updated_at = data['updated_at']
   
   @classmethod
   def save(cls, datos):
    query = "INSERT INTO usuarios (nombre, apellido, email, password) VALUES(%(nombre)s, %(apellido)s, %(email)s, %(password)s);"
    return connectToMySQL(DATABASE).query_db(query, datos)

   @classmethod
   def get_by_email(cls, email):
    query = "SELECT * FROM usuarios WHERE email = %(email)s LIMIT 1;"
    datos = {"email": email.lower()}
    resultado = connectToMySQL(DATABASE).query_db(query, datos)

    if resultado:
        return cls(resultado[0])

    return None

   @classmethod
   def get_by_id(cls, usuario_id):
    query = "SELECT * FROM usuarios WHERE id = %(id)s LIMIT 1;"
    datos = {"id": usuario_id}
    resultado = connectToMySQL(DATABASE).query_db(query, datos)

    if resultado:
        return cls(resultado[0])

    return None

   @classmethod
   def get_all(cls):
    query = "SELECT * FROM usuarios;"
    resultados = connectToMySQL(DATABASE).query_db(query)
    if resultados is False:
        return []
    usuarios = []

    for usuario in resultados:
        usuarios.append( cls(usuario) )
    return usuarios

   @staticmethod
   def validar_usuario(usuario):
    errores = []
    nombre = usuario.get("nombre", "").strip()
    apellido = usuario.get("apellido", "").strip()
    email = usuario.get("email", "").strip().lower()
    password = usuario.get("password", "")
    password2 = usuario.get("password2", "")

    if not nombre:
        errores.append("El nombre es obligatorio.")
    elif len(nombre) < 2:
        errores.append("El nombre debe tener al menos 2 caracteres.")
    elif not nombre.isalpha():
        errores.append("El nombre solo puede contener letras.")

    if not apellido:
        errores.append("El apellido es obligatorio.")
    elif len(apellido) < 2:
        errores.append("El apellido debe tener al menos 2 caracteres.")
    elif not apellido.isalpha():
        errores.append("El apellido solo puede contener letras.")

    if not email:
        errores.append("El correo electrónico es obligatorio.")
    elif not EMAIL_REGEX.fullmatch(email):
        errores.append("El formato del correo electrónico no es válido.")
    elif Usuario.get_by_email(email):
        errores.append("El correo electrónico ya está registrado.")

    if not password.strip():
        errores.append("La contraseña es obligatoria.")
    elif len(password) < 8:
        errores.append("La contraseña debe tener al menos 8 caracteres.")
    elif not any(caracter.isupper() for caracter in password):
        errores.append("La contraseña debe incluir al menos una letra mayúscula.")
    elif not any(caracter.isdigit() for caracter in password):
        errores.append("La contraseña debe incluir al menos un número.")

    if not password2:
        errores.append("Debes confirmar la contraseña.")
    elif password != password2:
        errores.append("Las contraseñas no coinciden.")

    return errores

