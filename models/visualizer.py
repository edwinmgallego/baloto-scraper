import matplotlib.pyplot as plt
import pandas as pd
from models.database import DatabaseModel

class DataVisualizer:
    def __init__(self):
        self.db = DatabaseModel()
        # Estilo oscuro tipo terminal de trading
        plt.style.use('dark_background')

    def plot_frecuencia_balotas(self, tipo_sorteo):
        """Genera un gráfico de barras de calor para las balotas principales."""
        conexion = self.db.conectar()
        query = f"SELECT b1, b2, b3, b4, b5 FROM sorteos_baloto WHERE tipo_sorteo = '{tipo_sorteo}'"
        df = pd.read_sql(query, conexion)
        conexion.close()

        if df.empty:
            return None

        # Aplanamos todas las balotas en una sola lista para contarlas
        todas_las_balotas = df.values.flatten()
        frecuencias = pd.Series(todas_las_balotas).value_counts().sort_index()

        # Creamos la figura y el lienzo
        fig, ax = plt.subplots(figsize=(10, 5), dpi=100)
        fig.patch.set_facecolor('#242424') # Fondo de la ventana
        ax.set_facecolor('#1e1e1e') # Fondo del gráfico

        # Dibujamos las barras (Verde Wall Street)
        ax.bar(frecuencias.index, frecuencias.values, color='#00C853', alpha=0.8, edgecolor='white', linewidth=0.5)
        
        # Personalización de textos
        ax.set_title(f"Distribución de Calor Histórico - {tipo_sorteo.upper()}", color='white', fontsize=14, pad=15, weight='bold')
        ax.set_xlabel("Número de Balota (1 al 43)", color='#aaaaaa', fontsize=11)
        ax.set_ylabel("Veces que ha salido", color='#aaaaaa', fontsize=11)
        
        # Cuadrícula y ejes
        ax.set_xticks(range(1, 44))
        ax.tick_params(colors='#aaaaaa', labelsize=8)
        ax.grid(color='#333333', linestyle='--', linewidth=0.5, axis='y')

        # Ajuste de márgenes
        plt.tight_layout()
        
        return fig