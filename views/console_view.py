class ConsoleView:
    def mostrar_menu(self):
        print("\n" + "="*40)
        print("   🎱 SISTEMA MAESTRO BALOTO MVC 🎱")
        print("="*40)
        print("1. 🔄 Actualizar Base de Datos (Scraper)")
        print("2. 📊 Ver Estadísticas (Calientes/Fríos)")
        print("3. 🧠 Consultar Inteligencia Artificial")
        print("4. 🥊 Combate: IA vs Estadística")
        print("5. ⏳ Viaje en el Tiempo (Backtesting)")
        print("6. 🚪 Salir")
        return input("\nSeleccione una opción: ")

    def mostrar_mensaje(self, mensaje, exito=True):
        prefijo = "[✅]" if exito else "[❌]"
        print(f"{prefijo} {mensaje}")

    def mostrar_tabla_recomendaciones(self, tipo, caliente, tibia, fria):
        print(f"\n--- 🎟️ RECOMENDACIONES {tipo.upper()} ---")
        print(f"🔥 Caliente: {caliente[0]} | SB: [{caliente[1]}]")
        print(f"🌤️ Tibia:    {tibia[0]} | SB: [{tibia[1]}]")
        print(f"🧊 Fría:     {fria[0]} | SB: [{fria[1]}]")
        
        
    def mostrar_combate(self, jugada, super_est, super_ia):
        print("\n" + "="*55)
        print("                 🏆 RESULTADO FINAL 🏆")
        print("="*55)
        print("Para que la pelea sea justa, le dimos a ambos sistemas")
        print(f"el Top 5 Histórico de balotas: {jugada}")
        print("-" * 55)
        
        print("📊 ESQUINA ESTADÍSTICA:")
        print(f"🎟️ Tu Tiquete: {jugada[0]} - {jugada[1]} - {jugada[2]} - {jugada[3]} - {jugada[4]} | SB: [{super_est}]")
        print("   Razón: Combinó el Top 5 general con la SB más frecuente.\n")
        
        print("🧠 ESQUINA INTELIGENCIA ARTIFICIAL:")
        print(f"🎟️ Tu Tiquete: {jugada[0]} - {jugada[1]} - {jugada[2]} - {jugada[3]} - {jugada[4]} | SB: [{super_ia}]")
        print("   Razón: Encontró un patrón específico al ver esas 5 balotas juntas.")
        print("="*55 + "\n")
        
        if super_est == super_ia:
            print("🤝 ¡EMPATE TÉCNICO! Ambas ciencias llegaron a la misma conclusión.")
        else:
            print("⚔️ ¡DESACUERDO! Tienen opiniones diferentes. ¿A quién le apostarías?")
            
    def pedir_tipo_sorteo(self):
        print("\n--- Seleccione el Sorteo ---")
        print("1. Baloto")
        print("2. Revancha")
        op = input("Selección: ")
        return "Baloto" if op == "1" else "Revancha"

    def preguntar_guardar(self):
        return input("\n¿Deseas guardar esta predicción en la base de datos? (s/n): ").lower() == 's'
    
    
    # Añade esto al final de tu clase ConsoleView:
    def mostrar_backtesting(self, tipo, precision, reporte):
        print("\n" + "="*55)
        print(f"      ⏳ RESULTADOS DE BACKTESTING: {tipo.upper()} ⏳")
        print("="*55)
        print("La IA no pudo ver estos sorteos. Tuvo que predecirlos")
        print("basándose únicamente en su entrenamiento del pasado.\n")
        print(f"🎯 Precisión Real (Datos No Vistos): {precision:.2f}%\n")
        print("--- DETALLE DE LOS SORTEOS OCULTOS ---")
        
        for i, res in enumerate(reporte):
            marca = "✅ ACERTO" if res['sb_real'] == res['sb_predicha'] else "❌ FALLO"
            print(f"Sorteo -{i+1}: Balotas {res['jugada']}")
            print(f"           SB Real: [{res['sb_real']}] | Predicción IA: [{res['sb_predicha']}] -> {marca}\n")
        print("="*55 + "\n")