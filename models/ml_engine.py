import pandas as pd
import warnings
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from models.database import DatabaseModel

# Ignoramos advertencias
warnings.filterwarnings('ignore')

class MLEngine:
    def __init__(self):
        self.db = DatabaseModel()
        # Aumentamos los árboles a 200 para que tenga más capacidad de análisis
        self.modelo = RandomForestClassifier(n_estimators=200, max_depth=10, random_state=42)
        self.precision = 0.0
        self.entrenado = False

    def _crear_caracteristicas(self, df):
        """
        FEATURE ENGINEERING: Aquí ocurre la magia. 
        Calculamos contexto matemático extra para ayudar a la IA a pensar mejor.
        """
        # 1. Suma total de las balotas
        df['suma_total'] = df['b1'] + df['b2'] + df['b3'] + df['b4'] + df['b5']
        
        # 2. Conteo de números Pares e Impares
        df['pares'] = (df[['b1', 'b2', 'b3', 'b4', 'b5']] % 2 == 0).sum(axis=1)
        df['impares'] = 5 - df['pares']
        
        # 3. Rango (Distancia entre la balota más alta y la más baja)
        df['rango_dispersion'] = df[['b1', 'b2', 'b3', 'b4', 'b5']].max(axis=1) - df[['b1', 'b2', 'b3', 'b4', 'b5']].min(axis=1)
        
        return df

    def entrenar(self, tipo_sorteo):
        """Carga los datos, aplica ingeniería de características y entrena el modelo."""
        conexion = self.db.conectar()
        query = f"SELECT b1, b2, b3, b4, b5, super_balota FROM sorteos_baloto WHERE tipo_sorteo = '{tipo_sorteo}'"
        df = pd.read_sql(query, conexion)
        conexion.close()

        if len(df) < 100:
            return False # Faltan datos para entrenar

        # Separamos las balotas (X) y el objetivo (y)
        X_crudo = df[['b1', 'b2', 'b3', 'b4', 'b5']]
        y = df['super_balota']

        # APLICAMOS FEATURE ENGINEERING A LOS DATOS DE ENTRENAMIENTO
        X_optimizado = self._crear_caracteristicas(X_crudo.copy())

        # Entrenar el modelo con las nuevas pistas
        self.modelo.fit(X_optimizado, y)
        
        # Evaluar la precisión base
        predicciones = self.modelo.predict(X_optimizado)
        self.precision = accuracy_score(y, predicciones) * 100
        self.entrenado = True
        
        return True

    def predecir(self, b1, b2, b3, b4, b5):
        """Dado un arreglo de 5 balotas, predice la super balota usando el contexto."""
        if not self.entrenado:
            return 0 
            
        # Creamos un dataframe con la jugada
        jugada = pd.DataFrame({'b1': [b1], 'b2': [b2], 'b3': [b3], 'b4': [b4], 'b5': [b5]})
        
        # APLICAMOS FEATURE ENGINEERING A LA JUGADA NUEVA (Vital: debe tener las mismas columnas)
        jugada_optimizada = self._crear_caracteristicas(jugada.copy())
        
        # Retornamos la predicción
        return self.modelo.predict(jugada_optimizada)[0]
    
    def ejecutar_backtesting(self, tipo_sorteo, dias_ocultos=5):
        """Oculta los últimos sorteos, entrena con el pasado y evalúa el error real."""
        conexion = self.db.conectar()
        # Traemos la historia ordenada de más reciente a más antiguo
        query = f"SELECT b1, b2, b3, b4, b5, super_balota FROM sorteos_baloto WHERE tipo_sorteo = '{tipo_sorteo}' ORDER BY id_sorteo DESC"
        df = pd.read_sql(query, conexion)
        conexion.close()

        if len(df) < 100:
            return False, 0.0, []

        # 1. Separamos el presente (Test) del pasado (Train)
        # Los primeros N registros son los más recientes (los ocultos)
        test_df = df.head(dias_ocultos)
        train_df = df.iloc[dias_ocultos:]

        # 2. Preparamos variables
        X_train_crudo = train_df[['b1', 'b2', 'b3', 'b4', 'b5']]
        y_train = train_df['super_balota']
        
        X_test_crudo = test_df[['b1', 'b2', 'b3', 'b4', 'b5']]
        y_test = test_df['super_balota'].tolist()

        # 3. Aplicamos Feature Engineering a AMBOS (por separado para no hacer trampa)
        X_train_opt = self._crear_caracteristicas(X_train_crudo.copy())
        X_test_opt = self._crear_caracteristicas(X_test_crudo.copy())

        # 4. Entrenamos SOLO con el pasado
        self.modelo.fit(X_train_opt, y_train)
        
        # 5. Predecimos el presente oculto
        predicciones = self.modelo.predict(X_test_opt)
        
        # 6. Preparamos el reporte final
        precision_real = accuracy_score(y_test, predicciones) * 100
        
        reporte = []
        for i in range(dias_ocultos):
            jugada = X_test_crudo.iloc[i].tolist()
            reporte.append({
                'jugada': jugada,
                'sb_real': y_test[i],
                'sb_predicha': predicciones[i]
            })
            
        return True, precision_real, reporte