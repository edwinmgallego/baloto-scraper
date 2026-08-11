import pandas as pd
import numpy as np
import warnings
from sklearn.ensemble import RandomForestClassifier
from sklearn.decomposition import PCA
from sklearn.metrics import accuracy_score
from models.database import DatabaseModel

# Ignoramos advertencias de Pandas/Scikit-Learn para mantener la consola limpia
warnings.filterwarnings('ignore')

class QuantEngine:
    def __init__(self):
        self.db = DatabaseModel()
        
        # 1. MODELO INSTITUCIONAL: Bosque Aleatorio más robusto para absorber el ruido
        self.modelo = RandomForestClassifier(n_estimators=300, max_depth=12, min_samples_split=4, random_state=42)
        
        # 2. REDUCCIÓN DE DIMENSIONALIDAD (PCA)
        # Retendremos el 95% de la "varianza pura" descartando el ruido estocástico
        self.pca = PCA(n_components=0.95) 
        
        self.precision = 0.0
        self.entrenado = False

    def _calcular_latencia(self, df):
        """
        REVERSIÓN A LA MEDIA: Mide el 'salto' o distancia temporal de las balotas
        respecto al sorteo inmediatamente anterior.
        """
        df = df.copy()
        for i in range(1, 6):
            col = f'b{i}'
            df[f'latencia_{col}'] = df[col].diff().fillna(0).abs()
        return df

    def _crear_caracteristicas_cuantitativas(self, df):
        """
        FEATURE ENGINEERING FINANCIERO:
        Modelamos las balotas como activos volátiles.
        """
        df = df.copy()
        
        # --- A. SEÑALES DE ALTA FRECUENCIA (Momentum) ---
        df['suma_total'] = df[['b1', 'b2', 'b3', 'b4', 'b5']].sum(axis=1)
        # Medias Móviles
        df['sma_3'] = df['suma_total'].rolling(window=3, min_periods=1).mean()
        df['sma_10'] = df['suma_total'].rolling(window=10, min_periods=1).mean()
        # Cruce de Medias (Momentum)
        df['momentum'] = np.where(df['sma_3'] > df['sma_10'], 1, -1)
        
        # --- B. MODELO OCULTO DE MARKOV (Regímenes Estocásticos) ---
        df['volatilidad'] = df['suma_total'].rolling(window=5, min_periods=1).std().fillna(0)
        umbral_volatilidad = df['volatilidad'].median()
        # Estado 1: Mercado Agitado (Caos) | Estado 0: Mercado Lateral (Calma)
        df['regimen_markov'] = np.where(df['volatilidad'] > umbral_volatilidad, 1, 0)
        
        # --- C. MÉTRICAS BÁSICAS DE DISPERSIÓN ---
        df['pares'] = (df[['b1', 'b2', 'b3', 'b4', 'b5']] % 2 == 0).sum(axis=1)
        df['rango_dispersion'] = df[['b1', 'b2', 'b3', 'b4', 'b5']].max(axis=1) - df[['b1', 'b2', 'b3', 'b4', 'b5']].min(axis=1)
        
        df = df.fillna(0)
        return df

    def entrenar(self, tipo_sorteo):
        """Pipeline Cuantitativo: Carga, transforma, reduce y entrena."""
        conexion = self.db.conectar()
        # IMPORTANTE: Orden histórico real (ASC) vital para cálculos financieros
        query = f"SELECT id_sorteo, b1, b2, b3, b4, b5, super_balota FROM sorteos_baloto WHERE tipo_sorteo = '{tipo_sorteo}' ORDER BY id_sorteo ASC"
        df = pd.read_sql(query, conexion)
        conexion.close()

        if len(df) < 100:
            return False

        # Predecir el futuro (shift -1)
        df['target_sb'] = df['super_balota'].shift(-1)
        df = df.dropna()

        X_crudo = df[['b1', 'b2', 'b3', 'b4', 'b5']]
        y = df['target_sb']

        # 1. Feature Engineering Quant
        X_avanzado = self._crear_caracteristicas_cuantitativas(X_crudo)
        X_avanzado = self._calcular_latencia(X_avanzado)

        # 2. PCA: Filtramos el ruido 
        X_pca = self.pca.fit_transform(X_avanzado)

        # 3. Entrenamiento con el fondo filtrado
        self.modelo.fit(X_pca, y)
        
        predicciones = self.modelo.predict(X_pca)
        self.precision = accuracy_score(y, predicciones) * 100
        self.entrenado = True
        
        return True

    def predecir(self, b1, b2, b3, b4, b5):
        if not self.entrenado:
            return 0 
            
        jugada = pd.DataFrame({'b1': [b1], 'b2': [b2], 'b3': [b3], 'b4': [b4], 'b5': [b5]})
        
        jugada_avanzada = self._crear_caracteristicas_cuantitativas(jugada)
        jugada_avanzada = self._calcular_latencia(jugada_avanzada)
        jugada_pca = self.pca.transform(jugada_avanzada)
        
        return int(self.modelo.predict(jugada_pca)[0])

    def ejecutar_backtesting(self, tipo_sorteo, dias_ocultos=5):
        conexion = self.db.conectar()
        query = f"SELECT id_sorteo, b1, b2, b3, b4, b5, super_balota FROM sorteos_baloto WHERE tipo_sorteo = '{tipo_sorteo}' ORDER BY id_sorteo ASC"
        df = pd.read_sql(query, conexion)
        conexion.close()

        if len(df) < 100:
            return False, 0.0, []

        df['target_sb'] = df['super_balota'].shift(-1)
        df = df.dropna()

        train_df = df.iloc[:-dias_ocultos]
        test_df = df.iloc[-dias_ocultos:]

        X_train_crudo = train_df[['b1', 'b2', 'b3', 'b4', 'b5']]
        y_train = train_df['target_sb']
        X_test_crudo = test_df[['b1', 'b2', 'b3', 'b4', 'b5']]
        y_test = test_df['target_sb'].tolist()

        X_train_avz = self._crear_caracteristicas_cuantitativas(X_train_crudo)
        X_train_avz = self._calcular_latencia(X_train_avz)
        X_train_pca = self.pca.fit_transform(X_train_avz)
        self.modelo.fit(X_train_pca, y_train)

        X_test_avz = self._crear_caracteristicas_cuantitativas(X_test_crudo)
        X_test_avz = self._calcular_latencia(X_test_avz)
        X_test_pca = self.pca.transform(X_test_avz)
        
        predicciones = self.modelo.predict(X_test_pca)
        precision_real = accuracy_score(y_test, predicciones) * 100
        
        reporte = []
        for i in range(dias_ocultos):
            jugada = X_test_crudo.iloc[i].tolist()
            reporte.append({
                'jugada': jugada,
                'sb_real': int(y_test[i]),
                'sb_predicha': int(predicciones[i])
            })
            
        return True, precision_real, reporte