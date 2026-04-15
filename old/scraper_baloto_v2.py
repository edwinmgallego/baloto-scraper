import os
import asyncio
import re
import pandas as pd
from playwright.async_api import async_playwright
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()
URL = os.getenv("URL_BALOTO", "https://baloto.com/resultados")

async def extraer_baloto():
    resultados = []
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True) 
        page = await browser.new_page()
        
        print(f"Cargando la página: {URL}")
        # Aumentamos un poco el tiempo de espera inicial por si la web está lenta
        await page.goto(URL, timeout=60000)
        
        # Esperamos a que la tabla "results-table" cargue
        await page.wait_for_selector("#results-table")
        
        # ---------------------------------------------------------
        # BLOQUE ANTIMODALES: Destruimos el pop-up promocional
        # ---------------------------------------------------------
        print("Eliminando pop-up promocional de la vista...")
        await page.wait_for_timeout(2000) # Pequeña pausa para que el pop-up aparezca
        await page.evaluate("""
            // Buscamos cualquier modal o sombra de fondo y la eliminamos del HTML
            const modals = document.querySelectorAll('.modal, .modal-backdrop');
            modals.forEach(m => m.remove());
            document.body.classList.remove('modal-open');
            document.body.style.overflow = 'auto'; // Restauramos el scroll
        """)
        # ---------------------------------------------------------
        
        pagina_actual = 1
        
        # Ciclo infinito que recorrerá TODAS las páginas hasta el final
        while True: 
            print(f"Extrayendo página {pagina_actual}...")
            
            filas = await page.locator("#results-table tbody tr").all()
            
            for fila in filas:
                texto_fecha = await fila.locator("td").nth(1).inner_text()
                texto_resultado = await fila.locator("td").nth(2).inner_text()
                
                es_revancha = await fila.locator("td").nth(0).locator("img[src*='revancha-kind']").count() > 0
                tipo_sorteo = "Revancha" if es_revancha else "Baloto"
                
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
            
            # Buscamos el botón de la paginación que dice "Siguiente"
            boton_siguiente = page.locator("a.btn-yellow:has-text('Siguiente')")
            
            # Si el botón existe, hacemos clic. Si no existe, es porque llegamos a la última página.
            if await boton_siguiente.count() > 0:
                # force=True le dice a Playwright: "Haz clic sin importar si hay otro div flotando encima"
                await boton_siguiente.click(force=True)
                await page.wait_for_timeout(2000) # Pausa para que la red traiga la siguiente tabla
                pagina_actual += 1
            else:
                print("¡Fin de la paginación! Se han recorrido todas las páginas.")
                break
                
        await browser.close()
        
    # Guardamos en CSV
    df = pd.DataFrame(resultados)
    archivo_salida = "resultados_baloto_completo.csv"
    df.to_csv(archivo_salida, index=False, encoding='utf-8')
    
    print("\n--- RESUMEN DE EXTRACCIÓN ---")
    print(f"Total registros extraídos: {len(df)}")
    print(f"Total de páginas procesadas: {pagina_actual}")
    print(f"\nArchivo guardado como: {archivo_salida}")

if __name__ == "__main__":
    asyncio.run(extraer_baloto())