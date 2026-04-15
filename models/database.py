import os
import mysql.connector
from dotenv import load_dotenv

load_dotenv()

class DatabaseModel:
    def __init__(self):
        self.host = os.getenv("DB_HOST", "localhost")
        self.user = os.getenv("DB_USER", "root")
        self.password = os.getenv("DB_PASSWORD", "")
        self.database = os.getenv("DB_NAME", "loteria_db_baloto")

    def conectar(self):
        """Crea y retorna la conexión a MySQL."""
        try:
            return mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database
            )
        except mysql.connector.Error as e:
            # En MVC estricto, el modelo no hace prints.
            # Debería lanzar una excepción para que el Controlador avise a la Vista.
            raise Exception(f"Error de conexión a la BD: {e}")

    def ejecutar_consulta(self, query, params=None):
        """Ejecuta un SELECT y retorna los resultados."""
        conexion = self.conectar()
        cursor = conexion.cursor(dictionary=True) # Retorna diccionarios en vez de tuplas
        cursor.execute(query, params or ())
        resultados = cursor.fetchall()
        cursor.close()
        conexion.close()
        return resultados