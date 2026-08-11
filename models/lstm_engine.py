import os
# Suprimimos las advertencias técnicas de TensorFlow en la consola
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'

import pandas as pd
import numpy as np
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout
from sklearn.preprocessing import MinMaxScaler
from models.database import DatabaseModel

class LSTMEngine:
    def __init__(self):
        self.db = DatabaseModel()
        self.modelo = None
        self.scaler = MinMaxScaler()
        self.window_size = 5 # La IA mirará 5 sorteos hacia atrás para predecir el futuro
        self.entrenado = False
        self.precision = 0.0

    def entrenar(self, tipo_sorteo):
        """Entrena la Red Neuronal LSTM para entender las secuencias de tiempo."""
        conexion = self.db.conectar()
        query = f"SELECT b1, b2, b3, b4, b5, super_balota FROM sorteos_baloto WHERE tipo_sorteo = '{tipo_sorteo}' ORDER BY id_sorteo ASC"
        df = pd.read_sql(query, conexion)
        conexion.close()

        if len(df) < 50:
            return False

        # Extraemos balotas y objetivo
        X_crudo = df[['b1', 'b2', 'b3', 'b4', 'b5']].values
        y_crudo = df['super_balota'].values

        # Deep Learning REQUIERE que los datos estén normalizados (entre 0 y 1)
        X_scaled = self.scaler.fit_transform(X_crudo)

        # 🧠 CREACIÓN DE LA SECUENCIA DE TIEMPO
        # En vez de darle una jugada, le damos "bloques de 5 jugadas consecutivas"
        X, y = [], []
        for i in range(len(X_scaled) - self.window_size):
            X.append(X_scaled[i : i + self.window_size])
            y.append(y_crudo[i + self.window_size])

        X = np.array(X)
        y = np.array(y)

        # 🏗️ CONSTRUCCIÓN DEL CEREBRO (Arquitectura LSTM)
        self.modelo = Sequential()
        # Capa de memoria temporal 1
        self.modelo.add(LSTM(64, return_sequences=True, input_shape=(self.window_size, 5)))
        self.modelo.add(Dropout(0.2)) # Apagamos el 20% de neuronas para evitar que memorice (evitar overfitting)
        # Capa de memoria temporal 2
        self.modelo.add(LSTM(32))
        self.modelo.add(Dropout(0.2))
        # Capa de salida: 17 opciones (0 al 16, correspondientes a la Super Balota)
        self.modelo.add(Dense(17, activation='softmax'))

        # Compilación del cerebro
        self.modelo.compile(optimizer='adam', loss='sparse_categorical_crossentropy', metrics=['accuracy'])
        
        # Entrenando (Hacemos 20 pasadas rápidas - epochs)
        historial = self.modelo.fit(X, y, epochs=20, batch_size=16, verbose=0)
        
        self.precision = historial.history['accuracy'][-1] * 100
        self.entrenado = True
        return True

    def predecir(self, tipo_sorteo):
        """Lee los últimos 5 sorteos de la base de datos y predice el que sigue."""
        if not self.entrenado:
            return 0
            
        # Para LSTM, no pasamos una jugada suelta, sino que leemos la historia reciente
        conexion = self.db.conectar()
        query = f"SELECT b1, b2, b3, b4, b5 FROM sorteos_baloto WHERE tipo_sorteo = '{tipo_sorteo}' ORDER BY id_sorteo DESC LIMIT {self.window_size}"
        df = pd.read_sql(query, conexion)
        conexion.close()

        # Invertimos el orden para que quede cronológicamente correcto (pasado -> presente)
        df = df.iloc[::-1]
        
        X_crudo = df.values
        X_scaled = self.scaler.transform(X_crudo)
        
        # Le damos a la matriz la forma 3D que pide TensorFlow (1 muestra, 5 tiempos, 5 características)
        X_input = np.array([X_scaled])

        # Extraemos las probabilidades de las neuronas de salida
        prediccion_proba = self.modelo.predict(X_input, verbose=0)[0]
        
        # La neurona que se "ilumine" más fuerte (argmax) es nuestra Super Balota
        sb_predicha = np.argmax(prediccion_proba)
        
        return int(sb_predicha)