import os
import pandas as pd
import mysql.connector
from dotenv import load_dotenv
import warnings

# Importamos las herramientas de Machine Learning
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report

warnings.filterwarnings('ignore')
load_dotenv()

def entrenar_modelo_baloto():
    print("🧠 INICIANDO PIPELINE DE MACHINE LEARNING...\n")
    
    # 1. EXTRACCIÓN DE DATOS (MySQL)
    try:
        conexion = mysql.connector.connect(
            host=os.getenv("DB_HOST", "localhost"),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", ""),
            database=os.getenv("DB_NAME", "loteria_db_baloto")
        )
        # Traemos solo los datos del Baloto tradicional para simplificar
        query = "SELECT b1, b2, b3, b4, b5, super_balota FROM sorteos_baloto WHERE tipo_sorteo = 'Baloto'"
        df = pd.read_sql(query, conexion)
        
    except Exception as e:
        print(f"[!] Error de BD: {e}")
        return
    finally:
        if 'conexion' in locals() and conexion.is_connected():
            conexion.close()

    if len(df) < 100:
        print("Necesitamos más datos históricos para entrenar a la IA.")
        return

    print(f"[*] Datos cargados exitosamente: {len(df)} sorteos.")

    # 2. PREPARACIÓN DE DATOS (Feature Engineering)
    # X = Las "características" (Features). Lo que usamos para predecir.
    X = df[['b1', 'b2', 'b3', 'b4', 'b5']]
    
    # y = El "objetivo" (Target). Lo que queremos predecir (La Super Balota).
    y = df['super_balota']

    # Dividimos los datos: 80% para que la IA estudie, 20% para hacerle un examen final
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    print("[*] Separación completada: 80% Entrenamiento, 20% Pruebas.")

    # 3. CREACIÓN Y ENTRENAMIENTO DEL MODELO
    print("\n🌲 Entrenando algoritmo Random Forest (Bosque Aleatorio)...")
    # Configuramos el modelo con 100 "árboles" de decisión
    modelo = RandomForestClassifier(n_estimators=100, max_depth=5, random_state=42)
    
    # ¡Aquí ocurre el Machine Learning! La IA intenta buscar patrones.
    modelo.fit(X_train, y_train)

    # 4. EVALUACIÓN (El examen final)
    # Le pedimos que prediga las super balotas del 20% de datos que no ha visto
    predicciones = modelo.predict(X_test)
    
    # Comparamos lo que dijo la IA vs lo que realmente salió ese día
    precision = accuracy_score(y_test, predicciones)
    
    print("========================================")
    print("         📊 RESULTADOS DE LA IA         ")
    print("========================================")
    print(f"Precisión del Modelo: {precision * 100:.2f}%")
    
    # Análisis de la realidad: Si elijo al azar entre 16 super balotas, 
    # mi probabilidad de acertar es del 6.25% (1/16).
    print(f"Probabilidad de acertar al puro azar: 6.25%")
    if precision > 0.0625:
        print("💡 ¡El modelo superó levemente al azar! (Probablemente un sesgo estadístico temporal)")
    else:
        print("🎲 El modelo no pudo superar al azar. ¡El caos domina a la lotería!")

    # 5. PREDICCIÓN DE UNA NUEVA JUGADA
    print("\n🔮 PREDICCIÓN EN VIVO")
    # Supongamos que estas son las 5 balotas que vas a jugar hoy
    mi_jugada = pd.DataFrame({'b1': [5], 'b2': [14], 'b3': [22], 'b4': [30], 'b5': [41]})
    
    # Le pedimos a la IA que nos recomiende la Super Balota para esa jugada
    super_predicha = modelo.predict(mi_jugada)
    
    print(f"Si juegas las balotas: 5 - 14 - 22 - 30 - 41")
    print(f"La Inteligencia Artificial sugiere la Super Balota: [{super_predicha[0]}]")
    print("========================================\n")

if __name__ == "__main__":
    entrenar_modelo_baloto()