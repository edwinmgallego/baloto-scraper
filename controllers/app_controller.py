import asyncio
from models.scraper import ScraperModel
from models.analytics import AnalyticsModel
from models.ml_engine import MLEngine
from views.console_view import ConsoleView
import os

class AppController:
    def __init__(self):
        self.view = ConsoleView()
        self.analytics = AnalyticsModel()
        self.ia = MLEngine()
        self.scraper = ScraperModel(os.getenv("URL_BALOTO"))

    def iniciar(self):
        while True:
            opcion = self.view.mostrar_menu()
            if opcion == "1":
                self.view.mostrar_mensaje("Iniciando scraper... por favor espere.")
                nuevos = asyncio.run(self.scraper.ejecutar())
                self.view.mostrar_mensaje(f"Scraping finalizado. {nuevos} nuevos registros.")
            elif opcion == "2":
                for t in ["Baloto", "Revancha"]:
                    c = self.analytics.generar_recomendacion(t, "Caliente")
                    tib = self.analytics.generar_recomendacion(t, "Tibia")
                    f = self.analytics.generar_recomendacion(t, "Fria")
                    self.view.mostrar_tabla_recomendaciones(t, c, tib, f)
            elif opcion == "3":
                self.ia.entrenar("Baloto")
                # Aquí podrías pedirle al usuario números para predecir
                self.view.mostrar_mensaje(f"IA Entrenada. Precisión: {self.ia.precision:.2f}%")
            elif opcion == "3":
                self.ia.entrenar("Baloto")
                self.view.mostrar_mensaje(f"IA Entrenada. Precisión en datos conocidos: {self.ia.precision:.2f}%")
            
            # --- CÓDIGO NUEVO AÑADIDO AQUÍ ---
            elif opcion == "4":
                self.view.mostrar_mensaje("Preparando el Gran Combate...")
                
                # 1. El controlador le pide los datos al Modelo Analítico
                top_5, super_est = self.analytics.obtener_top_historico("Baloto")
                
                # 2. Se asegura de que la IA esté entrenada
                if not self.ia.entrenado:
                    self.ia.entrenar("Baloto")
                
                # 3. Le pide la predicción al Modelo de IA
                super_ia = self.ia.predecir(*top_5)
                
                # 4. Le envía todo a la Vista para que lo dibuje
                self.view.mostrar_combate(top_5, super_est, super_ia)
            # ---------------------------------
            
            elif opcion == "5":
                break
            