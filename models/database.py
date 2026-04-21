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

    def guardar_prediccion(self, tipo_sorteo, estrategia, numeros, sb, metodo):
        """Guarda una jugada específica en la tabla de recomendaciones."""
        sql = """INSERT INTO recomendaciones_baloto 
                 (tipo_sorteo, estrategia, b1, b2, b3, b4, b5, super_balota, metodo) 
                 VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)"""
        try:
            # 1. CORRECCIÓN: Usamos tu método self.conectar()
            conexion = self.conectar()
            cursor = conexion.cursor()
            
            # 2. Blindaje: Forzamos a int nativo de Python
            datos = (tipo_sorteo, estrategia, int(numeros[0]), int(numeros[1]), 
                     int(numeros[2]), int(numeros[3]), int(numeros[4]), int(sb), metodo)
            
            cursor.execute(sql, datos)
            conexion.commit()
            cursor.close()
            conexion.close()
            return True
            
        except Exception as e:
            # 3. Evitamos los "fallos silenciosos"
            print(f"\n[❌] ERROR CRÍTICO EN DB: {e}")
            return False