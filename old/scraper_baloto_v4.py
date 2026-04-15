import os
import asyncio
import re
import mysql.connector
from playwright.async_api import async_playwright
from dotenv import load_dotenv

load_dotenv()
URL_BASE = os.getenv("URL_BALOTO", "https://baloto.com/resultados")

def obtener_total_registros():
    """Consulta cuántos sorteos ya tenemos en la BD para saber de dónde arrancar."""
    try:
        conexion = mysql.connector.connect(
            host=os.getenv("DB_HOST", "localhost"),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", ""),
            database=os.getenv("DB_NAME", "loteria_db_baloto")
        )
        cursor = conexion.cursor()
        cursor.execute("SELECT COUNT(*) FROM sorteos_baloto")
        return cursor.fetchone()[0]
    except mysql.connector.Error:
        return 0
    finally:
        if 'conexion' in locals() and conexion.is_connected():
            cursor.close()
            conexion.close()

def insertar_en_mysql(resultados_pagina):
    try:
        conexion = mysql.connector.connect(
            host=os.getenv("DB_HOST", "localhost"),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", ""),
            database=os.getenv("DB_NAME", "loteria_db_baloto")
        )
        cursor = conexion.cursor()
        
        sql_insert = """
            INSERT INTO sorteos_baloto 
            (tipo_sorteo, fecha, b1, b2, b3, b4, b5, super_balota) 
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """
        
        datos_a_insertar = [
            (r["Tipo_Sorteo"], r["Fecha"], r["B1"], r["B2"], r["B3"], r["B4"], r["B5"], r["SuperBalota"]) 
            for r in resultados_pagina
        ]
        
        cursor.executemany(sql_insert, datos_a_insertar)
        conexion.commit()
        print(f" [+] Lote de {cursor.rowcount} registros guardado exitosamente.")

    except mysql.connector.Error as error:
        print(f" [!] Error en MySQL: {error}")
    finally:
        if 'conexion' in locals() and conexion.is_connected():
            cursor.close()
            conexion.close()

async def extraer_y_guardar():
    registros_previos = obtener_total_registros()
    
    # Calculamos la página inicial asumiendo ~10 resultados por página.
    # Restamos 1 para solapar y asegurarnos de no saltarnos ningún sorteo
    pagina_actual = max(1, (registros_previos // 10) - 1)
    
    print(f"[*] Registros detectados en BD: {registros_previos}")
    print(f"[*] Reanudando automáticamente desde la página {pagina_actual}...")

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True) 
        context = await browser.new_context()
        page = await context.new_page()
        
        total_nuevos = 0
        
        while True: 
            # 1. Construir la URL exacta de la página
            url_objetivo = f"{URL_BASE}?page={pagina_actual}" if pagina_actual > 1 else URL_BASE
            
            print(f"--- Extrayendo {url_objetivo} ---")
            
            try:
                # Vamos directamente a la URL de esa página
                await page.goto(url_objetivo, timeout=60000)
                await page.wait_for_selector("#results-table tbody tr", timeout=30000)
            except Exception as e:
                print(f" [!] Error cargando la página {pagina_actual}. Asumiendo fin del scraping.")
                break
            
            # Extraer filas
            filas = await page.locator("#results-table tbody tr").all()
            resultados_temporales = []
            
            for fila in filas:
                columnas = await fila.locator("td").all()
                if len(columnas) < 3: continue
                
                texto_fecha = await columnas[1].inner_text()
                texto_resultado = await columnas[2].inner_text()
                
                es_revancha = await columnas[0].locator("img[src*='revancha-kind']").count() > 0
                tipo = "Revancha" if es_revancha else "Baloto"
                
                patron = r'(\d{1,2})\s*-\s*(\d{1,2})\s*-\s*(\d{1,2})\s*-\s*(\d{1,2})\s*-\s*(\d{1,2})\s*-\s*(\d{1,2})'
                match = re.search(patron, texto_resultado)
                
                if match:
                    resultados_temporales.append({
                        "Tipo_Sorteo": tipo, "Fecha": texto_fecha.strip(),
                        "B1": int(match.group(1)), "B2": int(match.group(2)),
                        "B3": int(match.group(3)), "B4": int(match.group(4)),
                        "B5": int(match.group(5)), "SuperBalota": int(match.group(6))
                    })
            
            if resultados_temporales:
                insertar_en_mysql(resultados_temporales)
                total_nuevos += len(resultados_temporales)
            
            # Verificamos si existe el botón siguiente para saber si continuamos el ciclo
            boton_siguiente = page.locator("a.btn-yellow:has-text('Siguiente')")
            if await boton_siguiente.count() > 0:
                pagina_actual += 1
                await page.wait_for_timeout(1000) # Pausa amigable para no atacar el servidor
            else:
                print("¡No hay botón Siguiente! Hemos llegado al final del histórico.")
                break
                
        await browser.close()
        print(f"\n=======================================================")
        print(f"PROCESO TERMINADO. Sorteos insertados en esta sesión: {total_nuevos}")
        print(f"=======================================================")

if __name__ == "__main__":
    asyncio.run(extraer_y_guardar())