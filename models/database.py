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
            conexion = self.conectar()
            cursor = conexion.cursor()
            
            # Blindaje: Forzamos a int nativo de Python para evitar errores de tipo
            datos = (tipo_sorteo, estrategia, int(numeros[0]), int(numeros[1]), 
                     int(numeros[2]), int(numeros[3]), int(numeros[4]), int(sb), metodo)
            
            cursor.execute(sql, datos)
            conexion.commit()
            cursor.close()
            conexion.close()
            return True
            
        except Exception as e:
            print(f"\n[❌] ERROR CRÍTICO EN DB: {e}")
            return False

    def limpiar_duplicados(self):
        """Elimina registros duplicados en la tabla sorteos_baloto y aplica el candado."""
        sql_delete = """
            DELETE t1 FROM sorteos_baloto t1
            INNER JOIN sorteos_baloto t2 
            WHERE t1.id_sorteo > t2.id_sorteo 
            AND t1.fecha = t2.fecha 
            AND t1.tipo_sorteo = t2.tipo_sorteo
        """
        try:
            conexion = self.conectar()
            cursor = conexion.cursor()
            
            # 1. Ejecutamos el borrado de clones
            cursor.execute(sql_delete)
            filas_borradas = cursor.rowcount
            
            # 2. Intentamos crear el "candado" de seguridad
            try:
                cursor.execute("ALTER TABLE sorteos_baloto ADD UNIQUE(tipo_sorteo, fecha)")
            except:
                pass # Si el candado ya existe, ignoramos el error en silencio
                
            conexion.commit()
            cursor.close()
            conexion.close()
            return True, filas_borradas
            
        except Exception as e:
            print(f"\n[❌] ERROR AL LIMPIAR DB: {e}")
            return False, 0