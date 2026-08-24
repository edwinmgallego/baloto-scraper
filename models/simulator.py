import random
import mysql.connector
from models.database import DatabaseModel

class MonteCarloSimulator:
    def __init__(self):
        self.db = DatabaseModel()
        self.crear_tabla_simulacion()

    def crear_tabla_simulacion(self):
        """Crea la tabla si no existe para almacenar el ruido (Muestreo Negativo)."""
        conexion = self.db.conectar()
        cursor = conexion.cursor()
        query = """
        CREATE TABLE IF NOT EXISTS simulacion_publico (
            id_simulacion INT AUTO_INCREMENT PRIMARY KEY,
            id_sorteo INT,
            tipo_sorteo VARCHAR(20),
            b1 INT, b2 INT, b3 INT, b4 INT, b5 INT,
            super_balota INT,
            INDEX (id_sorteo)
        )
        """
        cursor.execute(query)
        conexion.commit()
        conexion.close()

    def generar_muestreo_negativo(self, tipo_sorteo, muestras_por_sorteo=500, log_callback=None):
        """Genera miles de jugadas aleatorias perdedoras por cada sorteo real."""
        conexion = self.db.conectar()
        cursor = conexion.cursor()

        # Buscamos sorteos de la tabla principal que aún no existan en la simulación
        query_pendientes = f"""
        SELECT id_sorteo FROM sorteos_baloto 
        WHERE tipo_sorteo = '{tipo_sorteo}' 
        AND id_sorteo NOT IN (
            SELECT DISTINCT id_sorteo FROM simulacion_publico WHERE tipo_sorteo = '{tipo_sorteo}'
        )
        """
        cursor.execute(query_pendientes)
        sorteos = cursor.fetchall()

        if not sorteos:
            if log_callback: log_callback(f"[✅] Los sorteos de {tipo_sorteo} ya tienen su simulación de público al día.")
            conexion.close()
            return

        if log_callback: log_callback(f"[⏳] Inyectando {muestras_por_sorteo} jugadas negativas para {len(sorteos)} sorteos...")

        lote_inserts = []
        total_inyectado = 0

        for (id_sorteo,) in sorteos:
            for _ in range(muestras_por_sorteo):
                # Generamos una jugada aleatoria (Balotas 1 al 43) y SB (1 al 16)
                jugada = sorted(random.sample(range(1, 44), 5))
                sb = random.randint(1, 17) # 17 porque range excluye el último
                
                lote_inserts.append((id_sorteo, tipo_sorteo, jugada[0], jugada[1], jugada[2], jugada[3], jugada[4], sb))

            # Disparamos a la base de datos en bloques de 5,000 para proteger la RAM
            if len(lote_inserts) >= 5000:
                cursor.executemany(
                    "INSERT INTO simulacion_publico (id_sorteo, tipo_sorteo, b1, b2, b3, b4, b5, super_balota) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
                    lote_inserts
                )
                conexion.commit()
                total_inyectado += len(lote_inserts)
                lote_inserts = []

        # Inyectamos el remanente si quedó alguno pendiente
        if lote_inserts:
            cursor.executemany(
                "INSERT INTO simulacion_publico (id_sorteo, tipo_sorteo, b1, b2, b3, b4, b5, super_balota) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
                lote_inserts
            )
            conexion.commit()
            total_inyectado += len(lote_inserts)

        if log_callback: log_callback(f"[✅] ¡Matriz de ruido creada! {total_inyectado:,} jugadas fantasma insertadas en MySQL.")
        conexion.close()