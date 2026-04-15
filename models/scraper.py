import re
import asyncio
from playwright.async_api import async_playwright
from models.database import DatabaseModel

class ScraperModel:
    def __init__(self, url_base):
        self.url_base = url_base
        self.db = DatabaseModel()

    async def ejecutar(self):
        registros_previos = self._obtener_total_bd()
        pagina_inicio = max(1, (registros_previos // 10) - 1)
        total_nuevos = 0

        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            pagina_actual = pagina_inicio

            while True:
                url = f"{self.url_base}?page={pagina_actual}" if pagina_actual > 1 else self.url_base
                try:
                    await page.goto(url, timeout=60000)
                    await page.wait_for_selector("#results-table tbody tr", timeout=30000)
                except: break

                filas = await page.locator("#results-table tbody tr").all()
                datos_pagina = []
                for fila in filas:
                    cols = await fila.locator("td").all()
                    if len(cols) < 3: continue
                    
                    # Lógica de extracción (idéntica a tu v4)
                    res_text = await cols[2].inner_text()
                    match = re.search(r'(\d+)\s*-\s*(\d+)\s*-\s*(\d+)\s*-\s*(\d+)\s*-\s*(\d+)\s*-\s*(\d+)', res_text)
                    if match:
                        datos_pagina.append((
                            "Revancha" if "revancha" in (await cols[0].locator("img").get_attribute("src")) else "Baloto",
                            (await cols[1].inner_text()).strip(),
                            int(match.group(1)), int(match.group(2)), int(match.group(3)),
                            int(match.group(4)), int(match.group(5)), int(match.group(6))
                        ))
                
                if datos_pagina:
                    self._guardar_lote(datos_pagina)
                    total_nuevos += len(datos_pagina)

                if await page.locator("a.btn-yellow:has-text('Siguiente')").count() > 0:
                    pagina_actual += 1
                else: break
            
            await browser.close()
        return total_nuevos

    def _obtener_total_bd(self):
        res = self.db.ejecutar_consulta("SELECT COUNT(*) as total FROM sorteos_baloto")
        return res[0]['total'] if res else 0

    def _guardar_lote(self, lote):
        sql = "INSERT INTO sorteos_baloto (tipo_sorteo, fecha, b1, b2, b3, b4, b5, super_balota) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)"
        conexion = self.db.conectar()
        cursor = conexion.cursor()
        cursor.executemany(sql, lote)
        conexion.commit()
        cursor.close()
        conexion.close()