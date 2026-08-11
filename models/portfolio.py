import pandas as pd
import random
from models.database import DatabaseModel

class PortfolioGenerator:
    def __init__(self):
        self.db = DatabaseModel()
        # Precios actuales (aprox) en Colombia
        self.precio_baloto = 5700
        self.precio_revancha = 2100 # Se suma al Baloto (5700 + 2100 = 7800)

    def generar_portafolio(self, tipo_sorteo):
        """Genera 4 jugadas diversificadas basadas en diferentes tesis matemáticas."""
        conexion = self.db.conectar()
        query = f"SELECT b1, b2, b3, b4, b5, super_balota FROM sorteos_baloto WHERE tipo_sorteo = '{tipo_sorteo}' ORDER BY id_sorteo ASC"
        df = pd.read_sql(query, conexion)
        conexion.close()

        if len(df) < 50:
            return False, []

        # 1. TENDENCIA (Los más frecuentes)
        todas_balotas = pd.concat([df['b1'], df['b2'], df['b3'], df['b4'], df['b5']])
        frecuencias = todas_balotas.value_counts()
        top_frecuentes = frecuencias.head(15).index.tolist()
        sb_frecuente = df['super_balota'].value_counts().idxmax()

        # 2. LATENCIA (Los más dormidos / Sobrevendidos)
        ultimos_20 = df.tail(20)
        balotas_recientes = pd.concat([ultimos_20['b1'], ultimos_20['b2'], ultimos_20['b3'], ultimos_20['b4'], ultimos_20['b5']]).unique()
        balotas_dormidas = [x for x in range(1, 44) if x not in balotas_recientes]
        
        # Si por alguna razón matemática casi todos salieron (raro), forzamos usando los menos frecuentes históricos
        if len(balotas_dormidas) < 5:
            balotas_dormidas = frecuencias.tail(15).index.tolist()
            
        sb_dormida = df['super_balota'].value_counts().idxmin()

        portafolio = []

        # 🎟️ Tiquete 1: Estadístico (Tendencia)
        portafolio.append({
            'nombre': 'Estadístico (Tendencia)',
            'numeros': sorted(random.sample(top_frecuentes[:10], 5)),
            'sb': int(sb_frecuente),
            'perfil': 'Bajo Riesgo Teórico (Sigue la ola de calor)'
        })

        # 🎟️ Tiquete 2: El Cazador (Reversión a la media)
        portafolio.append({
            'nombre': 'Cazador Quant (Reversión Media)',
            'numeros': sorted(random.sample(balotas_dormidas, 5)),
            'sb': int(sb_dormida),
            'perfil': 'Alto Riesgo (Espera corrección estadística)'
        })

        # 🎟️ Tiquete 3: Híbrido Quant
        mitad_frec = random.sample(top_frecuentes[:10], 3)
        mitad_dorm = random.sample(balotas_dormidas, 2)
        portafolio.append({
            'nombre': 'Híbrido (Diversificado)',
            'numeros': sorted(mitad_frec + mitad_dorm),
            'sb': random.randint(1, 16),
            'perfil': 'Riesgo Medio (Estrategia balanceada)'
        })

        # 🎟️ Tiquete 4: Estocástico (Caos Controlado Gaussiano)
        while True:
            t4_nums = sorted(random.sample(range(1, 44), 5))
            # Filtro Gaussiano: Solo aceptamos jugadas cuya suma total esté entre 90 y 130
            if 90 <= sum(t4_nums) <= 130:
                break
                
        portafolio.append({
            'nombre': 'Estocástico (Filtro Gaussiano)',
            'numeros': t4_nums,
            'sb': random.randint(1, 16),
            'perfil': 'Aleatorio, pero dentro del 70% de probabilidad normal'
        })

        return True, portafolio