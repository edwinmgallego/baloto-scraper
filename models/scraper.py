import re
import asyncio
from playwright.async_api import async_playwright
from models.database import DatabaseModel

class ScraperModel:
    def __init__(self, url_base):
        self.url_base = url_base
        self.db = DatabaseModel()

    async def ejecutar(self):
        total_nuevos = 0

        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            
            # SIEMPRE empezamos en la página 1 (donde están los sorteos más recientes)
            pagina_actual = 1

            while True:
                url = f"{self.url_base}?page={pagina_actual}" if pagina_actual > 1 else self.url_base
                try:
                    await page.goto(url, timeout=60000)
                    await page.wait_for_selector("#results-table tbody tr", timeout=30000)
                except: 
                    break

                filas = await page.locator("#results-table tbody tr").all()
                datos_pagina = []
                
                for fila in filas:
                    cols = await fila.locator("td").all()
                    if len(cols) < 3: continue
                    
                    res_text = await cols[2].inner_text()
                    match = re.search(r'(\d+)\s*-\s*(\d+)\s*-\s*(\d+)\s*-\s*(\d+)\s*-\s*(\d+)\s*-\s*(\d+)', res_text)
                    if match:
                        tipo_img = await cols[0].locator("img").get_attribute("src")
                        tipo = "Revancha" if tipo_img and "revancha" in tipo_img.lower() else "Baloto"
                        fecha = (await cols[1].inner_text()).strip()
                        
                        datos_pagina.append((
                            tipo, fecha,
                            int(match.group(1)), int(match.group(2)), int(match.group(3)),
                            int(match.group(4)), int(match.group(5)), int(match.group(6))
                        ))
                
                if datos_pagina:
                    # Guardamos el lote y revisamos cuántos fueron realmente NUEVOS
                    nuevos_en_pagina = self._guardar_lote(datos_pagina)
                    total_nuevos += nuevos_en_pagina
                    
                    # OPTIMIZACIÓN VITAL: Si la BD ignoró todos los registros (cero nuevos),
                    # significa que ya alcanzamos la historia conocida. ¡Detenemos el bot!
                    if nuevos_en_pagina == 0:
                        print(f"Página {pagina_actual}: Todos los registros ya existían. Deteniendo...")
                        break
                    else:
                        print(f"Página {pagina_actual}: {nuevos_en_pagina} sorteos nuevos insertados.")
                else:
                    break # No hay datos en la página

                # Ir a la siguiente página
                if await page.locator("a.btn-yellow:has-text('Siguiente')").count() > 0:
                    pagina_actual += 1
                else: 
                    break
            
            await browser.close()
        return total_nuevos

    def _obtener_total_bd(self):
        res = self.db.ejecutar_consulta("SELECT COUNT(*) as total FROM sorteos_baloto")
        return res[0]['total'] if res else 0

    def _guardar_lote(self, lote):
        # LA CLAVE: INSERT IGNORE para que si hay duplicados, MySQL los ignore sin lanzar error
        sql = """INSERT IGNORE INTO sorteos_baloto 
                 (tipo_sorteo, fecha, b1, b2, b3, b4, b5, super_balota) 
                 VALUES (%s, %s, %s, %s, %s, %s, %s, %s)"""
        try:
            conexion = self.db.conectar()
            cursor = conexion.cursor()
            cursor.executemany(sql, lote)
            
            # rowcount nos dice cuántos se guardaron con éxito
            insertados = cursor.rowcount 
            conexion.commit()
            cursor.close()
            conexion.close()
            
            # En MySQL, INSERT IGNORE a veces devuelve el doble o valores extraños en rowcount,
            # pero si es mayor a 0, sabemos que al menos uno entró. 
            return max(0, insertados)
        except Exception as e:
            print(f"Error guardando lote: {e}")
            return 0