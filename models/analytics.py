import pandas as pd
import random
from models.database import DatabaseModel

class AnalyticsModel:
    def __init__(self):
        self.db = DatabaseModel()

    def obtener_dataframe(self, tipo_sorteo):
        """Usa el conector de la BD para extraer datos y convertirlos a Pandas."""
        conexion = self.db.conectar()
        query = f"SELECT b1, b2, b3, b4, b5, super_balota FROM sorteos_baloto WHERE tipo_sorteo = '{tipo_sorteo}'"
        df = pd.read_sql(query, conexion)
        conexion.close()
        return df

    def _dividir_terciles(self, serie_numeros):
        """Lógica matemática para dividir balotas en 3 grupos de probabilidad."""
        frecuencias = serie_numeros.value_counts()
        tercio = len(frecuencias) // 3
        
        calientes = frecuencias.iloc[:tercio].index.tolist()
        tibios = frecuencias.iloc[tercio : 2*tercio].index.tolist()
        frios = frecuencias.iloc[2*tercio:].index.tolist()
        
        return calientes, tibios, frios

    def generar_recomendacion(self, tipo_sorteo, temperatura="Caliente"):
        """Devuelve una jugada aleatoria basada en el tercil seleccionado."""
        df = self.obtener_dataframe(tipo_sorteo)
        if df.empty:
            return [0,0,0,0,0], 0 # Valores por defecto si la BD está vacía

        # Apilamos las balotas en una sola serie
        balotas = pd.concat([df['b1'], df['b2'], df['b3'], df['b4'], df['b5']])
        super_balotas = df['super_balota']

        # Calculamos los terciles
        b_cal, b_tib, b_fri = self._dividir_terciles(balotas)
        s_cal, s_tib, s_fri = self._dividir_terciles(super_balotas)

        # Seleccionamos el grupo correcto según la orden del Controlador
        if temperatura == "Caliente":
            pool_b, pool_s = b_cal, s_cal
        elif temperatura == "Tibia":
            pool_b, pool_s = b_tib, s_tib
        else:
            pool_b, pool_s = b_fri, s_fri

        # Generamos la jugada sin repetir números principales
        jugada = random.sample(pool_b, 5)
        jugada.sort()
        super_b = random.choice(pool_s)

        return jugada, super_b
    
    def obtener_top_historico(self, tipo_sorteo):
        """Obtiene el Top 5 de balotas y la Súper Balota más frecuente"""
        df = self.obtener_dataframe(tipo_sorteo)
        if df.empty:
            return [0,0,0,0,0], 0

        balotas = pd.concat([df['b1'], df['b2'], df['b3'], df['b4'], df['b5']])
        top_5 = balotas.value_counts().head(5).index.tolist()
        top_5.sort()
        
        super_top = df['super_balota'].value_counts().index[0]
        
        return top_5, super_top