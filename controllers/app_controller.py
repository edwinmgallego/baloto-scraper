import asyncio
import os
from models.scraper import ScraperModel
from models.analytics import AnalyticsModel
from models.ml_engine import MLEngine
from models.database import DatabaseModel  # <-- 1. Importamos el modelo de BD
from views.console_view import ConsoleView

class AppController:
    def __init__(self):
        self.view = ConsoleView()
        self.analytics = AnalyticsModel()
        self.ia = MLEngine()
        self.scraper = ScraperModel(os.getenv("URL_BALOTO"))
        self.db = DatabaseModel()  # <-- 2. Le damos la herramienta al Controlador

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
                    
                    # Mostramos en pantalla
                    self.view.mostrar_tabla_recomendaciones(t, c, tib, f)
                    
                    # Guardamos automáticamente en la Base de Datos
                    # c[0] son las 5 balotas, c[1] es la super balota
                    if c[0]: self.db.guardar_prediccion(t, "Caliente", c[0], c[1], "Estadistica")
                    if tib[0]: self.db.guardar_prediccion(t, "Tibia", tib[0], tib[1], "Estadistica")
                    if f[0]: self.db.guardar_prediccion(t, "Fria", f[0], f[1], "Estadistica")
                    
                self.view.mostrar_mensaje("Estadísticas generadas y guardadas en la base de datos.")

            elif opcion == "3":
                # Solucionamos el bug: Ahora le preguntamos al usuario qué sorteo quiere
                tipo = self.view.pedir_tipo_sorteo()
                self.view.mostrar_mensaje(f"Entrenando IA para {tipo}...")
                
                if self.ia.entrenar(tipo):
                    self.view.mostrar_mensaje(f"IA Entrenada. Precisión en datos conocidos: {self.ia.precision:.2f}%")
                    
                    # Generamos una predicción
                    jugada_base, _ = self.analytics.obtener_top_historico(tipo)
                    prediccion_sb = self.ia.predecir(*jugada_base)
                    
                    print(f"\n🔮 Predicción IA para {tipo}:")
                    print(f"Balotas base: {jugada_base} | SB Predicha: [{prediccion_sb}]")
                    
                    # Preguntamos si desea guardarla
                    if self.view.preguntar_guardar():
                        self.db.guardar_prediccion(tipo, "IA_Optimizado", jugada_base, prediccion_sb, "Machine Learning")
                        self.view.mostrar_mensaje("Predicción de IA guardada.")
                else:
                    self.view.mostrar_mensaje("Faltan datos para entrenar este sorteo.", False)
            
            elif opcion == "4":
                self.view.mostrar_mensaje("Preparando el Gran Combate...")
                
                top_5, super_est = self.analytics.obtener_top_historico("Baloto")
                
                if not self.ia.entrenado:
                    self.ia.entrenar("Baloto")
                
                super_ia = self.ia.predecir(*top_5)
                self.view.mostrar_combate(top_5, super_est, super_ia)
                
                # Guardamos el resultado del combate
                self.db.guardar_prediccion("Baloto", "Top_Historico", top_5, super_est, "Estadistica")
                self.db.guardar_prediccion("Baloto", "Top_IA", top_5, super_ia, "Machine Learning")
                self.view.mostrar_mensaje("Resultados del combate registrados en la base de datos.")
            
           # ... (tu código de la opción 4) ...
            
            elif opcion == "5":
                tipo = self.view.pedir_tipo_sorteo()
                self.view.mostrar_mensaje(f"Viajando en el tiempo para {tipo}... Ocultando los últimos 5 sorteos.")
                
                exito, precision, reporte = self.ia.ejecutar_backtesting(tipo, dias_ocultos=5)
                
                if exito:
                    self.view.mostrar_backtesting(tipo, precision, reporte)
                else:
                    self.view.mostrar_mensaje("Error en backtesting: Faltan datos.", False)
            
            elif opcion == "6":
                break