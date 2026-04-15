import os
import pandas as pd
import mysql.connector
from dotenv import load_dotenv
import warnings

# Ignorar advertencias de Pandas sobre conexiones SQL nativas para mantener la consola limpia
warnings.filterwarnings('ignore', category=UserWarning)

load_dotenv()

def analizar_frecuencias():
    print("Iniciando análisis estadístico...\n")
    
    # 1. Conexión y Extracción (E -> T)
    try:
        conexion = mysql.connector.connect(
            host=os.getenv("DB_HOST", "localhost"),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", ""),
            database=os.getenv("DB_NAME", "loteria_db_baloto")
        )
        
        # Usamos Pandas para leer directamente desde MySQL a un DataFrame
        query = "SELECT tipo_sorteo, b1, b2, b3, b4, b5, super_balota FROM sorteos_baloto"
        df = pd.read_sql(query, conexion)

    except mysql.connector.Error as error:
        print(f"[!] Error de conexión: {error}")
        return
    finally:
        if 'conexion' in locals() and conexion.is_connected():
            conexion.close()

    if df.empty:
        print("La base de datos está vacía. Ejecuta el scraper primero.")
        return

    # 2. Transformación y Análisis por tipo de juego
    for tipo in ["Baloto", "Revancha"]:
        print(f"========================================")
        print(f"   📊 ESTADÍSTICAS HISTÓRICAS: {tipo.upper()}")
        print(f"========================================")

        # Filtramos el DataFrame por tipo de sorteo
        df_tipo = df[df['tipo_sorteo'] == tipo]
        total_sorteos = len(df_tipo)
        print(f"Total de sorteos analizados: {total_sorteos}\n")

        # --- A. ANÁLISIS DE BALOTAS PRINCIPALES (1-43) ---
        # Apilamos las 5 columnas en una sola gran serie matemática para contar frecuencias
        balotas_principales = pd.concat([
            df_tipo['b1'], df_tipo['b2'], df_tipo['b3'], 
            df_tipo['b4'], df_tipo['b5']
        ])
        
        # Calculamos frecuencias absolutas y relativas (%)
        frec_prin = balotas_principales.value_counts().reset_index()
        frec_prin.columns = ['Balota', 'Apariciones']
        frec_prin['Probabilidad (%)'] = (frec_prin['Apariciones'] / total_sorteos) * 100
        frec_prin['Probabilidad (%)'] = frec_prin['Probabilidad (%)'].round(2)

        print("[🔥] NÚMEROS CALIENTES (Principales)")
        print(frec_prin.head(5).to_string(index=False))
        print("\n[🧊] NÚMEROS FRÍOS (Principales)")
        print(frec_prin.tail(5).to_string(index=False))

        # --- B. ANÁLISIS DE SUPER BALOTA (1-16) ---
        frec_super = df_tipo['super_balota'].value_counts().reset_index()
        frec_super.columns = ['SuperBalota', 'Apariciones']
        frec_super['Probabilidad (%)'] = (frec_super['Apariciones'] / total_sorteos) * 100
        frec_super['Probabilidad (%)'] = frec_super['Probabilidad (%)'].round(2)

        print("\n[🌟] SUPER BALOTAS CALIENTES")
        print(frec_super.head(3).to_string(index=False))
        print("\n[❄️] SUPER BALOTAS FRÍAS")
        print(frec_super.tail(3).to_string(index=False))
        print("\n")

if __name__ == "__main__":
    analizar_frecuencias()