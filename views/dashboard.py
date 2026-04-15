import os
import pandas as pd
import mysql.connector
import streamlit as st
from dotenv import load_dotenv

# Configuración inicial de la página web
st.set_page_config(page_title="Baloto Analytics", page_icon="🎱", layout="wide")
load_dotenv()

# ==========================================
# MODELO (Conexión a Base de Datos)
# ==========================================
@st.cache_data # Esto guarda los datos en memoria para no saturar MySQL
def cargar_datos():
    try:
        conexion = mysql.connector.connect(
            host=os.getenv("DB_HOST", "localhost"),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", ""),
            database=os.getenv("DB_NAME", "loteria_db_baloto")
        )
        query = "SELECT tipo_sorteo, b1, b2, b3, b4, b5, super_balota FROM sorteos_baloto"
        df = pd.read_sql(query, conexion)
        conexion.close()
        return df
    except Exception as e:
        st.error(f"Error de conexión a la base de datos: {e}")
        return pd.DataFrame()

df = cargar_datos()

# ==========================================
# VISTA & CONTROLADOR (Interfaz Web)
# ==========================================
st.title("🎱 Dashboard de Inteligencia y Estadística: Baloto")

if df.empty:
    st.warning("No se encontraron datos en MySQL. ¡Asegúrate de correr el scraper primero!")
else:
    # --- BARRA LATERAL (Menú) ---
    st.sidebar.header("Filtros")
    tipo_juego = st.sidebar.selectbox("Selecciona el sorteo:", ["Baloto", "Revancha"])
    
    # Filtramos los datos según lo que elija el usuario
    df_filtrado = df[df['tipo_sorteo'] == tipo_juego]
    
    # --- SECCIÓN 1: KPIs (Métricas Principales) ---
    st.subheader(f"Resumen Histórico: {tipo_juego}")
    col1, col2, col3 = st.columns(3)
    
    todas_las_balotas = pd.concat([df_filtrado['b1'], df_filtrado['b2'], df_filtrado['b3'], df_filtrado['b4'], df_filtrado['b5']])
    balota_top = todas_las_balotas.value_counts().index[0]
    super_top = df_filtrado['super_balota'].value_counts().index[0]
    
    col1.metric("Total Sorteos Analizados", len(df_filtrado))
    col2.metric("Balota más frecuente (1-43)", int(balota_top))
    col3.metric("Súper Balota más frecuente (1-16)", int(super_top))
    
    st.divider()

    # --- SECCIÓN 2: Gráficos de Frecuencia ---
    st.subheader("📊 Frecuencia de Balotas")
    col_graf1, col_graf2 = st.columns(2)
    
    with col_graf1:
        st.write("**Top 10 Balotas Principales**")
        frecuencia_prin = todas_las_balotas.value_counts().head(10)
        st.bar_chart(frecuencia_prin, color="#1f77b4")
        
    with col_graf2:
        st.write("**Top 5 Súper Balotas**")
        frecuencia_super = df_filtrado['super_balota'].value_counts().head(5)
        st.bar_chart(frecuencia_super, color="#ff7f0e")

    st.divider()

    # --- SECCIÓN 3: Recomendador Interactivo ---
    st.subheader("🎯 Generador de Jugadas")
    st.write("Haz clic en el botón para generar una recomendación estadística basada en el Top 33% de los números más calientes.")
    
    if st.button("Generar Jugada Caliente 🔥", type="primary"):
        import random
        
        # Lógica rápida de terciles
        frec_prin = todas_las_balotas.value_counts()
        frec_sup = df_filtrado['super_balota'].value_counts()
        
        tercio_p = len(frec_prin) // 3
        tercio_s = len(frec_sup) // 3
        
        calientes_p = frec_prin.iloc[:tercio_p].index.tolist()
        calientes_s = frec_sup.iloc[:tercio_s].index.tolist()
        
        # Generar
        mi_jugada = random.sample(calientes_p, 5)
        mi_jugada.sort()
        mi_super = random.choice(calientes_s)
        
        st.success(f"**Tus 5 Balotas:** {mi_jugada[0]} - {mi_jugada[1]} - {mi_jugada[2]} - {mi_jugada[3]} - {mi_jugada[4]}")
        st.error(f"**Tu Súper Balota:** {mi_super}")