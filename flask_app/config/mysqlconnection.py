import os

import pymysql.cursors
from dotenv import load_dotenv


load_dotenv()

DATABASE = os.environ.get("DB_NAME", "esquema_organitask")


class MySQLConnection:
    def __init__(self, db):
        self.connection = pymysql.connect(
            host=os.environ.get("DB_HOST", "localhost"),
            port=int(os.environ.get("DB_PORT", "3306")),
            user=os.environ.get("DB_USER", "root"),
            password=os.environ.get("DB_PASSWORD", "root"),
            db=db,
            charset="utf8mb4",
            cursorclass=pymysql.cursors.DictCursor,
            autocommit=True,
        )

    def query_db(self, query, data=None):
        with self.connection.cursor() as cursor:
            try:
                formatted_query = cursor.mogrify(query, data)
                print("Running Query:", formatted_query)

                executable = cursor.execute(query, data)
                query_type = query.lstrip().lower()

                if query_type.startswith("insert"):
                    self.connection.commit()
                    return cursor.lastrowid

                if query_type.startswith("select"):
                    return cursor.fetchall()

                self.connection.commit()
                return executable

            except Exception as error:
                print("Something went wrong:", error)
                return False

            finally:
                self.connection.close()


def connectToMySQL(db):
    return MySQLConnection(db)