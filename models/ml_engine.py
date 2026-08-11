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
        FEATURE ENGINEERING CLÁSICO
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
            return False  # Faltan datos para entrenar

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
        
        # APLICAMOS FEATURE ENGINEERING A LA JUGADA NUEVA 
        jugada_optimizada = self._crear_caracteristicas(jugada.copy())
        
        # Retornamos la predicción
        return self.modelo.predict(jugada_optimizada)[0]

    def ejecutar_backtesting(self, tipo_sorteo, dias_ocultos=5):
        """
        Backtesting Avanzado (Walk-Forward Validation + Top-3 Probabilities)
        Adaptado específicamente para la IA Clásica.
        """
        conexion = self.db.conectar()
        query = f"SELECT id_sorteo, b1, b2, b3, b4, b5, super_balota FROM sorteos_baloto WHERE tipo_sorteo = '{tipo_sorteo}' ORDER BY id_sorteo ASC"
        df = pd.read_sql(query, conexion)
        conexion.close()

        if len(df) < 100:
            return False, 0.0, []

        # El objetivo es el sorteo futuro
        df['target_sb'] = df['super_balota'].shift(-1)
        df = df.dropna()

        reporte = []
        aciertos_top3 = 0

        # Validación Walk-Forward: Iteramos día por día en el periodo oculto
        for i in range(dias_ocultos, 0, -1):
            train_df = df.iloc[:-i]
            test_df = df.iloc[-i: -i+1 if i > 1 else None]

            # Preparar entrenamiento
            X_train_crudo = train_df[['b1', 'b2', 'b3', 'b4', 'b5']]
            y_train = train_df['target_sb']
            
            # Preparar prueba (solo el "hoy")
            X_test_crudo = test_df[['b1', 'b2', 'b3', 'b4', 'b5']]
            sb_real = int(test_df['target_sb'].iloc[0])

            # Aplicar Feature Engineering Clásico
            X_train_opt = self._crear_caracteristicas(X_train_crudo.copy())
            self.modelo.fit(X_train_opt, y_train)

            # Transformar la jugada de prueba
            X_test_opt = self._crear_caracteristicas(X_test_crudo.copy())
            
            # Extraer probabilidades
            probabilidades = self.modelo.predict_proba(X_test_opt)[0]
            clases = self.modelo.classes_
            
            # Unir las clases con sus probabilidades y ordenar de mayor a menor
            prob_df = pd.DataFrame({'sb': clases, 'prob': probabilidades})
            prob_df = prob_df.sort_values(by='prob', ascending=False)
            
            # Obtener el Top 3 de predicciones
            top_3_predicciones = prob_df.head(3)['sb'].astype(int).tolist()
            prediccion_principal = top_3_predicciones[0]
            
            # Evaluar si la Súper Balota real está en el Top 3
            en_top3 = sb_real in top_3_predicciones
            if en_top3:
                aciertos_top3 += 1
                
            jugada_base = X_test_crudo.iloc[0].tolist()
            
            marca = "✅ EN TOP 3" if en_top3 else "❌ FUERA DEL RADAR"
            reporte.append({
                'jugada': jugada_base,
                'sb_real': sb_real,
                'sb_predicha': f"{prediccion_principal} (Top 3: {top_3_predicciones})",
                'marca': marca
            })

        # Calculamos la precisión real basándonos en la métrica del Top-3
        precision_real = (aciertos_top3 / dias_ocultos) * 100
        return True, precision_real, reporte