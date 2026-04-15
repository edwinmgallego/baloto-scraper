import pandas as pd
import warnings
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from models.database import DatabaseModel

# Ignoramos advertencias de librerías de terceros para mantener limpia la consola
warnings.filterwarnings('ignore')

class MLEngine:
    def __init__(self):
        self.db = DatabaseModel()
        # Inicializamos el Random Forest
        self.modelo = RandomForestClassifier(n_estimators=100, random_state=42)
        self.precision = 0.0
        self.entrenado = False

    def entrenar(self, tipo_sorteo):
        """Carga los datos y entrena el modelo predictivo."""
        conexion = self.db.conectar()
        query = f"SELECT b1, b2, b3, b4, b5, super_balota FROM sorteos_baloto WHERE tipo_sorteo = '{tipo_sorteo}'"
        df = pd.read_sql(query, conexion)
        conexion.close()

        if len(df) < 100:
            return False # Faltan datos para entrenar

        # Separar variables predictoras (X) de la variable objetivo (y)
        X = df[['b1', 'b2', 'b3', 'b4', 'b5']]
        y = df['super_balota']

        # Entrenar el modelo
        self.modelo.fit(X, y)
        
        # Evaluar la precisión base
        predicciones = self.modelo.predict(X)
        self.precision = accuracy_score(y, predicciones) * 100
        self.entrenado = True
        
        return True

    def predecir(self, b1, b2, b3, b4, b5):
        """Dado un arreglo de 5 balotas, predice la super balota."""
        if not self.entrenado:
            return 0 # Falla segura si olvidan entrenarlo
            
        # Creamos un dataframe con la jugada
        jugada = pd.DataFrame({'b1': [b1], 'b2': [b2], 'b3': [b3], 'b4': [b4], 'b5': [b5]})
        
        # Retornamos la primera (y única) predicción
        return self.modelo.predict(jugada)[0]