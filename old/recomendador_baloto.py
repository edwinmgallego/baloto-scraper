import os
import pandas as pd
import mysql.connector
from dotenv import load_dotenv
import random
import warnings

warnings.filterwarnings('ignore', category=UserWarning)
load_dotenv()

def dividir_en_terciles(serie_numeros):
    frecuencias = serie_numeros.value_counts().reset_index()
    frecuencias.columns = ['Numero', 'Frecuencia']
    frecuencias = frecuencias.sort_values(by='Frecuencia', ascending=False)
    
    total_numeros = len(frecuencias)
    tercio = total_numeros // 3
    
    calientes = frecuencias.iloc[:tercio]['Numero'].tolist()
    tibios = frecuencias.iloc[tercio : 2*tercio]['Numero'].tolist()
    frios = frecuencias.iloc[2*tercio:]['Numero'].tolist()
    
    return calientes, tibios, frios

def generar_jugada(pool_principales, pool_super):
    principales = random.sample(pool_principales, 5)
    principales.sort()
    super_balota = random.choice(pool_super)
    return principales, super_balota

def guardar_recomendaciones_en_mysql(lista_recomendaciones):
    """Guarda todas las recomendaciones generadas en la base de datos"""
    try:
        conexion = mysql.connector.connect(
            host=os.getenv("DB_HOST", "localhost"),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", ""),
            database=os.getenv("DB_NAME", "loteria_db_baloto")
        )
        cursor = conexion.cursor()
        
        sql_insert = """
            INSERT INTO recomendaciones_baloto 
            (tipo_sorteo, estrategia, b1, b2, b3, b4, b5, super_balota) 
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """
        
        cursor.executemany(sql_insert, lista_recomendaciones)
        conexion.commit()
        print(f"\n[💾] Éxito: Se guardaron {cursor.rowcount} recomendaciones en la base de datos.")

    except mysql.connector.Error as error:
        print(f"\n[!] Error guardando en MySQL: {error}")
    finally:
        if 'conexion' in locals() and conexion.is_connected():
            cursor.close()
            conexion.close()

def recomendar_y_guardar():
    print("🔮 ANALIZANDO BASE DE DATOS Y GENERANDO RECOMENDACIONES...\n")
    
    try:
        conexion = mysql.connector.connect(
            host=os.getenv("DB_HOST", "localhost"),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", ""),
            database=os.getenv("DB_NAME", "loteria_db_baloto")
        )
        query = "SELECT tipo_sorteo, b1, b2, b3, b4, b5, super_balota FROM sorteos_baloto"
        df = pd.read_sql(query, conexion)
        
    except mysql.connector.Error as error:
        print(f"[!] Error conectando a la base de datos: {error}")
        return
    finally:
        if 'conexion' in locals() and conexion.is_connected():
            conexion.close()

    if df.empty:
        print("No hay datos suficientes para generar recomendaciones.")
        return

    # Lista para almacenar las jugadas que enviaremos a la base de datos
    datos_a_insertar = []

    for tipo in ["Baloto", "Revancha"]:
        df_tipo = df[df['tipo_sorteo'] == tipo]
        
        balotas_principales = pd.concat([
            df_tipo['b1'], df_tipo['b2'], df_tipo['b3'], 
            df_tipo['b4'], df_tipo['b5']
        ])
        super_balotas = df_tipo['super_balota']
        
        prin_cal, prin_tib, prin_frios = dividir_en_terciles(balotas_principales)
        sup_cal, sup_tib, sup_frios = dividir_en_terciles(super_balotas)
        
        # Generar
        jc_prin, jc_sb = generar_jugada(prin_cal, sup_cal)
        jt_prin, jt_sb = generar_jugada(prin_tib, sup_tib)
        jf_prin, jf_sb = generar_jugada(prin_frios, sup_frios)
        
        # Agregar a la lista de inserción para MySQL
        datos_a_insertar.extend([
            (tipo, "Caliente", jc_prin[0], jc_prin[1], jc_prin[2], jc_prin[3], jc_prin[4], jc_sb),
            (tipo, "Tibia", jt_prin[0], jt_prin[1], jt_prin[2], jt_prin[3], jt_prin[4], jt_sb),
            (tipo, "Fria", jf_prin[0], jf_prin[1], jf_prin[2], jf_prin[3], jf_prin[4], jf_sb)
        ])
        
        # Mostrar en consola
        print(f"========================================")
        print(f"      🎟️ RECOMENDACIONES {tipo.upper()}")
        print(f"========================================")
        print(f"[🔥] JUGADA CALIENTE: {jc_prin} | Super: [{jc_sb}]")
        print(f"[🌤️] JUGADA TIBIA:    {jt_prin} | Super: [{jt_sb}]")
        print(f"[🧊] JUGADA FRÍA:     {jf_prin} | Super: [{jf_sb}]\n")

    # Al finalizar el ciclo, guardamos todo en la base de datos de un solo golpe
    if datos_a_insertar:
        guardar_recomendaciones_en_mysql(datos_a_insertar)

if __name__ == "__main__":
    recomendar_y_guardar()
    