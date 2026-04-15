import os
import asyncio
import re
import pandas as pd
from playwright.async_api import async_playwright
from dotenv import load_dotenv

# Cargar variables de entorno (asegúrate de tener tu archivo .env configurado)
load_dotenv()
PAGES_TO_SCRAPE = int(os.getenv("PAGES_TO_SCRAPE", 3))
URL = os.getenv("URL_BALOTO", "https://baloto.com/resultados")

async def extraer_baloto():
    resultados = []
    
    async with async_playwright() as p:
        # Usamos Chromium. headless=True lo ejecuta en segundo plano (más rápido)
        browser = await p.chromium.launch(headless=True) 
        page = await browser.new_page()
        
        print(f"Cargando la página: {URL}")
        await page.goto(URL)
        
        # Esperamos a que la tabla "results-table" que vimos en tu HTML cargue
        await page.wait_for_selector("#results-table")
        
        for i in range(PAGES_TO_SCRAPE): 
            print(f"Extrayendo página {i+1} de {PAGES_TO_SCRAPE}...")
            
            # Buscamos todas las filas dentro del cuerpo de la tabla
            filas = await page.locator("#results-table tbody tr").all()
            
            for fila in filas:
                # Extraemos el texto de la fecha (la segunda columna en tu HTML)
                # y el resultado completo (la tercera columna)
                texto_fecha = await fila.locator("td").nth(1).inner_text()
                texto_resultado = await fila.locator("td").nth(2).inner_text()
                
                # Buscamos si hay una imagen de revancha en la primera columna
                es_revancha = await fila.locator("td").nth(0).locator("img[src*='revancha-kind']").count() > 0
                tipo_sorteo = "Revancha" if es_revancha else "Baloto"
                
                # Expresión regular ajustada para capturar los 6 números
                patron = r'(\d{1,2})\s*-\s*(\d{1,2})\s*-\s*(\d{1,2})\s*-\s*(\d{1,2})\s*-\s*(\d{1,2})\s*-\s*(\d{1,2})'
                match = re.search(patron, texto_resultado)
                
                if match:
                    resultados.append({
                        "Tipo_Sorteo": tipo_sorteo,
                        "Fecha": texto_fecha.strip(),
                        "B1": int(match.group(1)),
                        "B2": int(match.group(2)),
                        "B3": int(match.group(3)),
                        "B4": int(match.group(4)),
                        "B5": int(match.group(5)),
                        "SuperBalota": int(match.group(6))
                    })
            
            # Paginación
            try:
                # Buscamos el botón de la paginación que dice "Siguiente"
                boton_siguiente = page.locator("a.btn-yellow:has-text('Siguiente')")
                
                if await boton_siguiente.count() > 0:
                    await boton_siguiente.click()
                    # Pausa de 2 segundos para que la red cargue los nuevos datos
                    await page.wait_for_timeout(2000) 
                else:
                    break
                    
            except Exception as e:
                print(f"Fin de paginación o error: {e}")
                break
                
        await browser.close()
        
    # Guardamos en CSV (listo para importar a MySQL)
    df = pd.DataFrame(resultados)
    # Limpiamos el texto de la fecha (Ej: "1 de Abril de 2026" a formato fecha si es necesario luego)
    archivo_salida = "resultados_extraidos.csv"
    df.to_csv(archivo_salida, index=False, encoding='utf-8')
    
    print("\n--- RESUMEN DE EXTRACCIÓN ---")
    print(f"Total registros extraídos: {len(df)}")
    print(df.head())
    print(f"\nArchivo guardado como: {archivo_salida}")

if __name__ == "__main__":
    asyncio.run(extraer_baloto())
    