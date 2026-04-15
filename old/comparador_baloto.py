import os
import pandas as pd
import mysql.connector
from dotenv import load_dotenv
import warnings
from sklearn.ensemble import RandomForestClassifier

# Ignorar advertencias visuales
warnings.filterwarnings('ignore')
load_dotenv()

def el_gran_combate():
    print("🥊 EL GRAN COMBATE: ESTADÍSTICA VS INTELIGENCIA ARTIFICIAL 🥊\n")
    
    # 1. EXTRACCIÓN DE DATOS
    try:
        conexion = mysql.connector.connect(
            host=os.getenv("DB_HOST", "localhost"),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", ""),
            database=os.getenv("DB_NAME", "loteria_db_baloto")
        )
        query = "SELECT b1, b2, b3, b4, b5, super_balota FROM sorteos_baloto WHERE tipo_sorteo = 'Baloto'"
        df = pd.read_sql(query, conexion)
        
    except Exception as e:
        print(f"[!] Error de BD: {e}")
        return
    finally:
        if 'conexion' in locals() and conexion.is_connected():
            conexion.close()

    if len(df) < 100:
        print("Faltan datos para el combate.")
        return

    # =========================================================
    # ESQUINA IZQUIERDA: LA ESTADÍSTICA CLÁSICA (Recomendador)
    # =========================================================
    print("📊 Consultando a la Estadística Clásica...")
    
    # Sacamos el Top 5 histórico de balotas principales
    balotas_principales = pd.concat([df['b1'], df['b2'], df['b3'], df['b4'], df['b5']])
    top_5_frecuentes = balotas_principales.value_counts().head(5).index.tolist()
    top_5_frecuentes.sort() # Las ordenamos de menor a mayor
    
    # Sacamos la Super Balota más frecuente de la historia
    super_estadistica = df['super_balota'].value_counts().head(1).index[0]

    # =========================================================
    # ESQUINA DERECHA: MACHINE LEARNING (Inteligencia Artificial)
    # =========================================================
    print("🧠 Entrenando a la Inteligencia Artificial...")
    
    X = df[['b1', 'b2', 'b3', 'b4', 'b5']]
    y = df['super_balota']
    
    # Entrenamos el modelo con todos los datos
    modelo_ia = RandomForestClassifier(n_estimators=100, random_state=42)
    modelo_ia.fit(X, y)
    
    # Le pasamos el Top 5 de la estadística para ver qué predice la IA
    jugada_df = pd.DataFrame({
        'b1': [top_5_frecuentes[0]], 
        'b2': [top_5_frecuentes[1]], 
        'b3': [top_5_frecuentes[2]], 
        'b4': [top_5_frecuentes[3]], 
        'b5': [top_5_frecuentes[4]]
    })
    
    super_ia = modelo_ia.predict(jugada_df)[0]

    # =========================================================
    # RESULTADOS DEL COMBATE
    # =========================================================
    print("\n=======================================================")
    print("                 🏆 RESULTADO FINAL 🏆")
    print("=======================================================")
    print(f"JUGADA BASE (Top 5 Histórico): {top_5_frecuentes}")
    print("-------------------------------------------------------")
    print(f"La ESTADÍSTICA recomienda la Super Balota: [{super_estadistica}]")
    print("   -> Razón: Simplemente es la que más ha salido en general.")
    print("-------------------------------------------------------")
    print(f"La INTELIGENCIA ARTIFICIAL recomienda:     [{super_ia}]")
    print("   -> Razón: Encontró un 'patrón oculto' al combinar esos 5 números.")
    print("=======================================================\n")
    
    if super_estadistica == super_ia:
        print("🤝 ¡EMPATE TÉCNICO! Ambas ciencias llegaron a la misma conclusión.")
    else:
        print("⚔️ ¡DESACUERDO! Tienen opiniones diferentes. ¿A quién le apostarías?")

if __name__ == "__main__":
    el_gran_combate()