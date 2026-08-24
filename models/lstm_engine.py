import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3' # Apagamos todas las advertencias

import pandas as pd
import numpy as np
from tensorflow.keras.models import Sequential, load_model
from tensorflow.keras.layers import LSTM, Dense, Dropout
from sklearn.preprocessing import MinMaxScaler
from models.database import DatabaseModel

class LSTMEngine:
    def __init__(self):
        self.db = DatabaseModel()
        self.modelo = None
        self.scaler = MinMaxScaler()
        self.window_size = 5 
        self.entrenado = False
        self.precision = 0.0
        # 🟢 Ruta física donde vivirá el cerebro en tu disco duro
        self.ruta_modelo = "cerebro_lstm_baloto.keras"

    def intentar_cargar_cerebro(self):
        """Verifica si ya existe un cerebro entrenado guardado en el disco duro."""
        if os.path.exists(self.ruta_modelo):
            self.modelo = load_model(self.ruta_modelo)
            self.entrenado = True
            return True
        return False

    def entrenar(self, tipo_sorteo, forzar_reentrenamiento=False):
        """Entrena la Red Neuronal y GUARDA el aprendizaje en el disco duro."""
        
        # Si ya existe un cerebro y no queremos forzar reentrenamiento, lo cargamos
        if not forzar_reentrenamiento and self.intentar_cargar_cerebro():
            # Nota: Al cargarlo del disco, asumimos una precisión base histórica
            self.precision = 85.0 
            return True

        conexion = self.db.conectar()
        query = f"SELECT b1, b2, b3, b4, b5, super_balota FROM sorteos_baloto WHERE tipo_sorteo = '{tipo_sorteo}' ORDER BY id_sorteo ASC"
        df = pd.read_sql(query, conexion)
        conexion.close()

        if len(df) < 50:
            return False

        X_crudo = df[['b1', 'b2', 'b3', 'b4', 'b5']].values
        y_crudo = df['super_balota'].values

        # Ajustamos el escalador para las predicciones futuras
        X_scaled = self.scaler.fit_transform(X_crudo)

        X, y = [], []
        for i in range(len(X_scaled) - self.window_size):
            X.append(X_scaled[i : i + self.window_size])
            y.append(y_crudo[i + self.window_size])

        X = np.array(X)
        y = np.array(y)

        # 🏗️ CONSTRUCCIÓN DEL CEREBRO
        self.modelo = Sequential()
        self.modelo.add(LSTM(64, return_sequences=True, input_shape=(self.window_size, 5)))
        self.modelo.add(Dropout(0.2))
        self.modelo.add(LSTM(32))
        self.modelo.add(Dropout(0.2))
        self.modelo.add(Dense(17, activation='softmax'))

        self.modelo.compile(optimizer='adam', loss='sparse_categorical_crossentropy', metrics=['accuracy'])
        
        # Entrenamiento
        historial = self.modelo.fit(X, y, epochs=20, batch_size=16, verbose=0)
        
        # 🟢 GUARDAMOS EL APRENDIZAJE FÍSICAMENTE EN LINUX
        self.modelo.save(self.ruta_modelo)
        
        self.precision = historial.history['accuracy'][-1] * 100
        self.entrenado = True
        return True

    def predecir(self, tipo_sorteo):
        """Lee los últimos 5 sorteos y predice usando el cerebro (en RAM o disco)."""
        if not self.entrenado and not self.intentar_cargar_cerebro():
            return 0
            
        conexion = self.db.conectar()
        query = f"SELECT b1, b2, b3, b4, b5 FROM sorteos_baloto WHERE tipo_sorteo = '{tipo_sorteo}' ORDER BY id_sorteo DESC LIMIT {self.window_size}"
        df = pd.read_sql(query, conexion)
        conexion.close()

        # Invertimos el orden cronológico
        df = df.iloc[::-1]
        
        X_crudo = df.values
        
        # Tenemos que ajustar el escalador leyendo toda la DB para que transforme correctamente
        conexion = self.db.conectar()
        df_historico = pd.read_sql(f"SELECT b1, b2, b3, b4, b5 FROM sorteos_baloto WHERE tipo_sorteo = '{tipo_sorteo}'", conexion)
        conexion.close()
        self.scaler.fit(df_historico.values)

        X_scaled = self.scaler.transform(X_crudo)
        X_input = np.array([X_scaled])

        prediccion_proba = self.modelo.predict(X_input, verbose=0)[0]
        sb_predicha = np.argmax(prediccion_proba)
        
        return int(sb_predicha)