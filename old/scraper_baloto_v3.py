import os
import asyncio
import re
import mysql.connector
from playwright.async_api import async_playwright
from dotenv import load_dotenv

# 1. Cargar configuración
load_dotenv()
URL = os.getenv("URL_BALOTO", "https://baloto.com/resultados")

def insertar_en_mysql(resultados_pagina):
    try:
        conexion = mysql.connector.connect(
            host=os.getenv("DB_HOST", "localhost"),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", ""),
            database=os.getenv("DB_NAME", "loteria_db")
        )
        cursor = conexion.cursor()
        
        # SQL de inserción (MySQL se encarga de la columna 'creado_el' automáticamente)
        sql_insert = """
            INSERT INTO sorteos_baloto 
            (tipo_sorteo, fecha, b1, b2, b3, b4, b5, super_balota) 
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """
        
        datos_a_insertar = [
            (
                r["Tipo_Sorteo"], r["Fecha"], 
                r["B1"], r["B2"], r["B3"], r["B4"], r["B5"], 
                r["SuperBalota"]
            ) 
            for r in resultados_pagina
        ]
        
        cursor.executemany(sql_insert, datos_a_insertar)
        conexion.commit()
        print(f" [+] Lote de {cursor.rowcount} registros guardado.")

    except mysql.connector.Error as error:
        print(f" [!] Error en MySQL: {error}")
    finally:
        if 'conexion' in locals() and conexion.is_connected():
            cursor.close()
            conexion.close()

async def extraer_y_guardar():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True) 
        context = await browser.new_context()
        page = await context.new_page()
        
        print(f"Conectando a: {URL}")
        await page.goto(URL, timeout=60000)
        await page.wait_for_selector("#results-table")
        
        # Eliminar modal
        await page.wait_for_timeout(2000) 
        await page.evaluate("""
            const modals = document.querySelectorAll('.modal, .modal-backdrop');
            modals.forEach(m => m.remove());
            document.body.classList.remove('modal-open');
            document.body.style.overflow = 'auto';
        """)
        
        pagina_actual = 1
        total_final = 0
        
        while True: 
            print(f"--- Procesando página {pagina_actual} ---")
            
            await page.wait_for_selector("#results-table tbody tr", state="attached")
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
                total_final += len(resultados_temporales)
            
            # Paginación
            boton_siguiente = page.locator("a.btn-yellow:has-text('Siguiente')")
            if await boton_siguiente.count() > 0:
                await boton_siguiente.click(force=True)
                await page.wait_for_timeout(2500) 
                pagina_actual += 1
                
                # Limpieza de caché cada 50 páginas
                if pagina_actual % 50 == 0:
                    await page.reload()
                    await page.wait_for_timeout(3000)
            else:
                break
                
        await browser.close()
        print(f"\nPROCESO TERMINADO. Total insertados: {total_final}")

if __name__ == "__main__":
    asyncio.run(extraer_y_guardar())