import customtkinter as ctk
import threading
import asyncio
from models.scraper import ScraperModel
from models.analytics import AnalyticsModel
from models.ml_engine import MLEngine
from models.quant_engine import QuantEngine
from models.database import DatabaseModel
from models.portfolio import PortfolioGenerator
from models.simulator import MonteCarloSimulator
from models.lstm_engine import LSTMEngine
import os
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from models.visualizer import DataVisualizer

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")

class DesktopApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # --- Modelos ---
        self.db = DatabaseModel()
        self.analytics = AnalyticsModel()
        self.ia = MLEngine()
        self.quant = QuantEngine()
        self.portfolio = PortfolioGenerator()
        self.lstm = LSTMEngine()
        self.simulator = MonteCarloSimulator()
        self.visualizer = DataVisualizer()
        self.scraper = ScraperModel(os.getenv("URL_BALOTO", "https://baloto.com/resultados"))

        # --- Configuración de la Ventana ---
        self.title("Sistema Maestro Baloto - IA")
        self.geometry("950x650")
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- Panel Lateral ---
        self.sidebar = ctk.CTkFrame(self, width=220, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(11, weight=1) 

        self.logo_label = ctk.CTkLabel(self.sidebar, text="🎱 BALOTO IA", font=ctk.CTkFont(size=20, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))

        # Selector de Juego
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

        self.btn_quant = ctk.CTkButton(self.sidebar, text="📈 Modelo Quant (Simons)", command=self.run_quant, fg_color="#005b96", hover_color="#003f68")
        self.btn_quant.grid(row=7, column=0, padx=20, pady=10)
        
        self.btn_portafolio = ctk.CTkButton(self.sidebar, text="🎫 Armar Portafolio", command=self.run_portafolio, fg_color="#6A0DAD", hover_color="#4B0082")
        self.btn_portafolio.grid(row=8, column=0, padx=20, pady=10)

        self.btn_lstm = ctk.CTkButton(self.sidebar, text="🧠 Deep Learning (LSTM)", command=self.run_lstm, fg_color="#333333", hover_color="#1a1a1a")
        self.btn_lstm.grid(row=9, column=0, padx=20, pady=10)

        self.btn_limpiar = ctk.CTkButton(self.sidebar, text="🧹 Limpiar DB", command=self.run_limpiar, fg_color="#8B0000", hover_color="#5C0000")
        self.btn_limpiar.grid(row=10, column=0, padx=20, pady=10)
        self.btn_limpiar = ctk.CTkButton(self.sidebar, text="🧹 Limpiar DB", command=self.run_limpiar, fg_color="#8B0000", hover_color="#5C0000")
        self.btn_limpiar.grid(row=10, column=0, padx=20, pady=10)

        # --- NUEVO: Botón de Simulación ---
        self.btn_simulador = ctk.CTkButton(self.sidebar, text="🎲 Simular Fuerza Bruta", command=self.run_simulator, fg_color="#8B0000", hover_color="#660000")
        self.btn_simulador.grid(row=11, column=0, padx=20, pady=10)
        # Botón de Gráficas
        self.btn_graficas = ctk.CTkButton(
            self.sidebar, 
            text="📈 Ver Gráficas (Visual)", 
            command=self.run_graficas, 
            fg_color="#0055ff", 
            hover_color="#0033aa"
        )
        self.btn_graficas.grid(row=12, column=0, padx=20, pady=10) 
        
        # Asegúrate de empujar el weight de la fila al 13
        self.sidebar.grid_rowconfigure(13, weight=1)
        # Opcional: Asegúrate de cambiar el self.sidebar.grid_rowconfigure de la línea 28 de 11 a 12
        self.sidebar.grid_rowconfigure(12, weight=1)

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
            
            # Usamos self.after para que imprima en la consola gráfica de forma segura
            def actualizar_ui():
                self.log(f"[✅] Extracción finalizada. {nuevos} registros nuevos.")
                
                # 🟢 LA MAGIA DE LA AUTOMATIZACIÓN: 
                # Si entraron sorteos nuevos, borramos el cerebro viejo automáticamente.
                if nuevos > 0:
                    self.log("[♻️] Nuevos datos detectados. Aplicando 'amnesia programada' a la IA...")
                    ruta_cerebro = self.lstm.ruta_modelo
                    
                    if os.path.exists(ruta_cerebro):
                        os.remove(ruta_cerebro)
                        self.log("[🧠] El cerebro viejo fue eliminado. El sistema creará uno nuevo, más inteligente, en tu próxima predicción.")
            
            self.after(0, actualizar_ui)

        threading.Thread(target=tarea, daemon=True).start()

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
        self.log(f"\n[⏳] Iniciando Backtesting Walk-Forward para {tipo}...")
        exito, precision, reporte = self.ia.ejecutar_backtesting(tipo, 5)
        if exito:
            self.log(f"🎯 Eficiencia en Top-3 Probabilidades: {precision:.2f}%\n")
            for i, res in enumerate(reporte):
                self.log(f"Oculto -{len(reporte)-i}: Jugada {res['jugada']} | Real: [{res['sb_real']}] | Predicciones IA: [{res['sb_predicha']}] -> {res['marca']}")
        else:
            self.log("[❌] Error en backtesting.")

    def run_quant(self):
        tipo = self.juego_var.get()
        self.log(f"\n[📈] Iniciando Análisis Quant (Jim Simons) para {tipo}...")
        self.log("[⚙️] Aplicando: Modelos de Markov, Reversión a la Media y PCA...")
        
        if self.quant.entrenar(tipo):
            self.log(f"[✅] Entrenamiento Quant completado. Precisión teórica: {self.quant.precision:.2f}%")
            
            top_5, _ = self.analytics.obtener_top_historico(tipo)
            prediccion_sb = self.quant.predecir(*top_5)
            self.log(f"🔮 PREDICCIÓN QUANT: Para la jugada {top_5}, predice SB: [{prediccion_sb}]")
            
            self.db.guardar_prediccion(tipo, "Quant_Simons", top_5, prediccion_sb, "Quant Finance")
            self.log("[💾] Predicción Quant guardada en MySQL.")
            
            self.log("\n[⏳] Evaluando el Modelo Quant en 5 sorteos ocultos...")
            exito, precision, reporte = self.quant.ejecutar_backtesting(tipo, 5)
            if exito:
                self.log(f"🎯 Precisión Real Quant (Datos no vistos): {precision:.2f}%")
                for i, res in enumerate(reporte):
                    marca = "✅ ACERTÓ" if res['sb_real'] == res['sb_predicha'] else "❌ FALLÓ"
                    self.log(f" Oculto -{i+1}: {res['jugada']} | Real: [{res['sb_real']}] | Predijo: [{res['sb_predicha']}] -> {marca}")
        else:
            self.log("[❌] Error: Faltan datos para entrenar el modelo Quant.")
            
    def run_portafolio(self):
        tipo = self.juego_var.get()
        self.log(f"\n[🎫] Construyendo Portafolio Óptimo para {tipo}...")
        self.log("[⚙️] Calculando diversificación de riesgo y aplicando filtro de Gauss...")

        exito, tiquetes = self.portfolio.generar_portafolio(tipo)

        if exito:
            self.log(f"\n==================================================")
            self.log(f" 💼 PORTAFOLIO DE INVERSIÓN: {tipo.upper()}")
            self.log(f"==================================================")

            costo_unitario = 5700 if tipo == "Baloto" else 7800
            costo_total = costo_unitario * len(tiquetes)

            for i, tiq in enumerate(tiquetes):
                nums_str = " - ".join([str(n).zfill(2) for n in tiq['numeros']])
                sb_str = str(tiq['sb']).zfill(2)
                
                self.log(f"\n🎟️ TIQUETE {i+1}: {tiq['nombre']}")
                self.log(f"   Estrategia: {tiq['perfil']}")
                self.log(f"   Jugada: [ {nums_str} ]  🔴 SB: [ {sb_str} ]")

                self.db.guardar_prediccion(tipo, tiq['nombre'], tiq['numeros'], tiq['sb'], "Portafolio")

            # --- NUEVO: Análisis Cuantitativo contra el Universo de Jugadores ---
            combinaciones_totales = 15401568
            apuestas_promedio = 400000
            prob_caer_hoy = (apuestas_promedio / combinaciones_totales) * 100
            riesgo_compartido = 2.56 # Distribución de Poisson para 400k apuestas (1 - e^-lambda)
            
            self.log(f"\n💰 INVERSIÓN TOTAL REQUERIDA: ${costo_total:,.0f} COP")
            self.log(f"--------------------------------------------------")
            self.log(f"📊 ANÁLISIS DEL ENTORNO (COMPETENCIA):")
            self.log(f"   • Universo matemático: {combinaciones_totales:,} combinaciones posibles.")
            self.log(f"   • Jugadores estimados hoy: ~{apuestas_promedio:,}.")
            self.log(f"   • Prob. de que alguien gane el acumulado hoy: {prob_caer_hoy:.2f}%")
            self.log(f"   • Riesgo de premio compartido (si ganamos): {riesgo_compartido}%")
            self.log("==================================================")
            self.log("[💾] Las 4 estrategias han sido guardadas en la Base de Datos.")
        else:
            self.log("[❌] Error: No hay suficientes datos para armar el portafolio.")

    def run_lstm(self):
        tipo = self.juego_var.get()
        self.log(f"\n[🧠] Encendiendo Red Neuronal Recurrente (LSTM) para {tipo}...")
        self.log("[⚙️] Evaluando secuencias temporales... (El entrenamiento tomará entre 15 y 30 segundos)")
        
        def entrenar_y_predecir():
            if self.lstm.entrenar(tipo):
                prediccion_sb = self.lstm.predecir(tipo)
                
                # 🟢 En lugar de imprimir directamente, le pedimos al hilo principal (GUI) que lo haga
                def actualizar_interfaz():
                    self.log(f"[✅] Entrenamiento Deep Learning completado.")
                    self.log(f"🔮 PREDICCIÓN RED NEURONAL: Basado en los últimos 5 sorteos, predice SB: [{prediccion_sb}]")
                    self.log("[💾] Nota: Las predicciones de Deep Learning son experimentales (High-Tech).")
                
                self.after(0, actualizar_interfaz)
            else:
                def mostrar_error():
                    self.log("[❌] Error: Faltan datos en la base de datos para entrenar la red neuronal.")
                
                self.after(0, mostrar_error)
                
        # Lanzamos el entrenamiento en un hilo separado
        threading.Thread(target=entrenar_y_predecir, daemon=True).start()
            
    def run_limpiar(self):
        self.log("\n[🧹] Analizando la base de datos en busca de sorteos duplicados...")
        exito, eliminados = self.db.limpiar_duplicados()
        
        if exito:
            if eliminados > 0:
                self.log(f"[✅] ¡Limpieza exitosa! Se eliminaron {eliminados} clones que hacían trampa.")
                self.log("[🔒] Se aplicó un candado de seguridad: El Scraper ya no podrá guardar duplicados.")
            else:
                self.log("[✅] La base de datos ya está impecable. No se encontraron duplicados.")
        else:
            self.log("[❌] Error crítico al intentar limpiar la base de datos. Asegúrate de haber actualizado 'models/database.py'.")


    def run_simulator(self):
        tipo = self.juego_var.get()
        self.log(f"\n[🎲] Iniciando Muestreo Negativo (Monte Carlo) para {tipo}...")
        self.log("[⚠️] Prepárate, inyectando miles de jugadas fantasma en MySQL...")
        
        def tarea():
            # Ejecutamos la simulación pasándole self.log para que hable en pantalla
            self.simulator.generar_muestreo_negativo(tipo, muestras_por_sorteo=500, log_callback=self.log)
            
            def actualizar_ui():
                self.log("[🚀] Proceso de Fuerza Bruta finalizado.")
                self.log(f"[🧠] Tu IA ahora tiene un 'océano de fracasos' para aprender a discriminar.")
            
            self.after(0, actualizar_ui)

        threading.Thread(target=tarea, daemon=True).start()

    def run_graficas(self):
        tipo = self.juego_var.get()
        self.log(f"\n[📈] Generando motor gráfico para {tipo}...")
        
        # Generamos la figura desde nuestro nuevo módulo
        fig = self.visualizer.plot_frecuencia_balotas(tipo)
        
        if fig is None:
            self.log("[❌] Error: No hay datos suficientes para graficar.")
            return

        # Creamos una ventana emergente
        ventana_grafica = ctk.CTkToplevel(self)
        ventana_grafica.title(f"Análisis Visual - {tipo}")
        ventana_grafica.geometry("1000x550")
        
        # Aseguramos que la ventana aparezca en frente
        ventana_grafica.attributes('-topmost', True)
        
        # Incrustamos Matplotlib en la ventana de CustomTkinter
        canvas = FigureCanvasTkAgg(fig, master=ventana_grafica)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        
        self.log(f"[✅] Gráfica de calor generada exitosamente en ventana emergente.")

# --- Asegúrate de pegar la función antes de esto ---

if __name__ == "__main__":
    app = DesktopApp()
    app.mainloop()