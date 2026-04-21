import customtkinter as ctk
import threading
import asyncio
from models.scraper import ScraperModel
from models.analytics import AnalyticsModel
from models.ml_engine import MLEngine
from models.database import DatabaseModel
import os

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")

class DesktopApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # --- Modelos ---
        self.db = DatabaseModel()
        self.analytics = AnalyticsModel()
        self.ia = MLEngine()
        self.scraper = ScraperModel(os.getenv("URL_BALOTO", "https://baloto.com/resultados"))

        # --- Configuración de la Ventana ---
        self.title("Sistema Maestro Baloto - IA")
        self.geometry("950x650")
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- Panel Lateral ---
        self.sidebar = ctk.CTkFrame(self, width=220, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(8, weight=1)

        self.logo_label = ctk.CTkLabel(self.sidebar, text="🎱 BALOTO IA", font=ctk.CTkFont(size=20, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))

        # 🟢 NUEVO: Selector de Juego
        self.juego_var = ctk.StringVar(value="Baloto")
        self.selector_juego = ctk.CTkSegmentedButton(self.sidebar, values=["Baloto", "Revancha"], variable=self.juego_var)
        self.selector_juego.grid(row=1, column=0, padx=10, pady=(0, 20), sticky="ew")

        # Botones
        self.btn_scraper = ctk.CTkButton(self.sidebar, text="🔄 Actualizar DB", command=self.run_scraper)
        self.btn_scraper.grid(row=2, column=0, padx=20, pady=10)

        self.btn_stats = ctk.CTkButton(self.sidebar, text="📊 Calientes/Fríos", command=self.run_stats)
        self.btn_stats.grid(row=3, column=0, padx=20, pady=10)

        self.btn_ia = ctk.CTkButton(self.sidebar, text="🧠 Predecir (IA)", command=self.run_ia)
        self.btn_ia.grid(row=4, column=0, padx=20, pady=10)
        
        self.btn_combate = ctk.CTkButton(self.sidebar, text="🥊 IA vs Estadística", command=self.run_combate)
        self.btn_combate.grid(row=5, column=0, padx=20, pady=10)

        self.btn_backtest = ctk.CTkButton(self.sidebar, text="⏳ Backtesting", command=self.run_backtest)
        self.btn_backtest.grid(row=6, column=0, padx=20, pady=10)

        # --- Pantalla Principal ---
        self.main_frame = ctk.CTkFrame(self)
        self.main_frame.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")
        self.main_frame.grid_rowconfigure(1, weight=1)
        self.main_frame.grid_columnconfigure(0, weight=1)

        self.lbl_titulo = ctk.CTkLabel(self.main_frame, text="Terminal de Datos y Predicciones", font=ctk.CTkFont(size=18, weight="bold"))
        self.lbl_titulo.grid(row=0, column=0, padx=20, pady=10, sticky="w")

        self.consola = ctk.CTkTextbox(self.main_frame, font=ctk.CTkFont(family="Consolas", size=14))
        self.consola.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="nsew")
        
        self.log("Sistema Iniciado. Selecciona un juego arriba y presiona un botón...\n")

    def log(self, mensaje):
        """Imprime en la pantalla y hace scroll automático"""
        self.consola.insert("end", mensaje + "\n")
        self.consola.see("end")

    # --- Lógica de los Botones ---
    
    def run_scraper(self):
        self.log("\n[⏳] Iniciando motor de extracción...")
        def tarea():
            nuevos = asyncio.run(self.scraper.ejecutar())
            self.log(f"[✅] Extracción finalizada. {nuevos} registros nuevos.")
        threading.Thread(target=tarea).start()

    def run_stats(self):
        tipo = self.juego_var.get()
        self.log(f"\n[📊] Calculando estadísticas para {tipo}...")
        
        c = self.analytics.generar_recomendacion(tipo, "Caliente")
        t = self.analytics.generar_recomendacion(tipo, "Tibia")
        f = self.analytics.generar_recomendacion(tipo, "Fria")
        
        self.log(f"--- 🎟️ RECOMENDACIONES {tipo.upper()} ---")
        if c[0]: self.log(f"🔥 Caliente: {c[0]} | SB: [{c[1]}]")
        if t[0]: self.log(f"🌤️ Tibia:    {t[0]} | SB: [{t[1]}]")
        if f[0]: self.log(f"🧊 Fría:     {f[0]} | SB: [{f[1]}]")
        
        # Guardado en DB
        if c[0]: self.db.guardar_prediccion(tipo, "Caliente", c[0], c[1], "Estadistica")
        if t[0]: self.db.guardar_prediccion(tipo, "Tibia", t[0], t[1], "Estadistica")
        if f[0]: self.db.guardar_prediccion(tipo, "Fria", f[0], f[1], "Estadistica")
        self.log("[💾] Estadísticas guardadas en MySQL.")

    def run_ia(self):
        tipo = self.juego_var.get()
        self.log(f"\n[🧠] Entrenando IA con Feature Engineering para {tipo}...")
        if self.ia.entrenar(tipo):
            self.log(f"[✅] Entrenamiento completado. Precisión en datos conocidos: {self.ia.precision:.2f}%")
            top_5, _ = self.analytics.obtener_top_historico(tipo)
            prediccion_sb = self.ia.predecir(*top_5)
            self.log(f"🔮 PREDICCIÓN IA: Para las balotas base {top_5}, predice SB: [{prediccion_sb}]")
            
            self.db.guardar_prediccion(tipo, "IA_Desktop", top_5, prediccion_sb, "Machine Learning")
            self.log("[💾] Predicción de IA guardada en MySQL.")
        else:
            self.log("[❌] Error: Faltan datos.")

    def run_combate(self):
        tipo = self.juego_var.get()
        self.log(f"\n[🥊] Preparando Gran Combate para {tipo}...")
        top_5, super_est = self.analytics.obtener_top_historico(tipo)
        
        if not self.ia.entrenado:
            self.ia.entrenar(tipo)
        super_ia = self.ia.predecir(*top_5)
        
        self.log("="*50)
        self.log(f"🏆 COMBATE: JUGADA BASE {top_5}")
        self.log(f"📊 ESQUINA ESTADÍSTICA recomienda SB: [{super_est}]")
        self.log(f"🧠 ESQUINA IA recomienda SB:          [{super_ia}]")
        
        if super_est == super_ia:
            self.log("🤝 ¡EMPATE TÉCNICO! Ambas coinciden.")
        else:
            self.log("⚔️ ¡DESACUERDO! Tienen opiniones diferentes.")
        self.log("="*50)
        
        self.db.guardar_prediccion(tipo, "Top_Historico", top_5, super_est, "Estadistica")
        self.db.guardar_prediccion(tipo, "Top_IA", top_5, super_ia, "Machine Learning")

    def run_backtest(self):
        tipo = self.juego_var.get()
        self.log(f"\n[⏳] Iniciando Backtesting para {tipo} (Ocultando 5 sorteos)...")
        exito, precision, reporte = self.ia.ejecutar_backtesting(tipo, 5)
        if exito:
            self.log(f"🎯 Precisión Real (Datos No Vistos): {precision:.2f}%\n")
            for i, res in enumerate(reporte):
                marca = "✅ ACERTÓ" if res['sb_real'] == res['sb_predicha'] else "❌ FALLÓ"
                self.log(f"Oculto -{i+1}: {res['jugada']} | Real: [{res['sb_real']}] | Predijo: [{res['sb_predicha']}] -> {marca}")
        else:
            self.log("[❌] Error en backtesting.")

if __name__ == "__main__":
    app = DesktopApp()
    app.mainloop()