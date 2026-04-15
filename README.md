# 🎱 Sistema Maestro Baloto: Data Pipeline & Predicción

Un proyecto *End-to-End* de Ingeniería de Datos, Análisis Estadístico y Machine Learning aplicado al histórico de sorteos de la lotería "Baloto" y "Revancha" en Colombia. 

Este sistema automatiza la extracción de datos desde la web, los almacena en un Data Warehouse relacional, calcula frecuencias estadísticas y entrena modelos de Inteligencia Artificial para evaluar probabilidades predictivas, todo bajo una arquitectura de software limpia y escalable.

## 🚀 Características Principales

* **Web Scraping Resiliente:** Extracción automatizada de más de 1,000 sorteos históricos sorteando paginaciones y modales web utilizando `Playwright` asíncrono.
* **Arquitectura MVC:** Separación estricta de responsabilidades (Modelo-Vista-Controlador) para garantizar la mantenibilidad y escalabilidad del código.
* **Análisis Estadístico:** Cálculo matemático de frecuencias absolutas y relativas (terciles) para determinar los números "Calientes", "Tibios" y "Fríos" respetando espacios muestrales independientes (Balotas 1-43 vs Súper Balota 1-16).
* **Machine Learning:** Implementación de un modelo `RandomForestClassifier` (Scikit-Learn) para evaluar la predictibilidad del azar e ilustrar conceptos de *Data Leakage* y correlación vs. causalidad.
* **Interfaces Duales:** Interfaz interactiva de consola (CLI) y Dashboard web interactivo construido con `Streamlit`.

## 🛠️ Stack Tecnológico

* **Lenguaje:** Python 3.11+
* **Ingeniería de Datos:** Playwright (Scraping asíncrono)
* **Base de Datos:** MySQL (Conector `mysql-connector-python`)
* **Análisis de Datos:** Pandas
* **Machine Learning:** Scikit-Learn
* **Frontend / Dashboard:** Streamlit
* **Gestión de Entorno:** `python-dotenv`

## 📂 Estructura del Proyecto

El proyecto sigue el patrón de diseño Modelo-Vista-Controlador (MVC):

```text
proyecto_baloto/
│
├── .env                  # Credenciales de base de datos (No versionado)
├── .gitignore            # Reglas de exclusión para Git
├── requerimientos.txt    # Dependencias del proyecto
├── main.py               # Punto de entrada de la aplicación de consola CLI
├── app.py                # Punto de entrada del Dashboard Web (Streamlit)
│
├── models/               # Lógica de negocio y acceso a datos
│   ├── database.py       # Conexión centralizada a MySQL
│   ├── scraper.py        # Algoritmos de extracción con Playwright
│   ├── analytics.py      # Lógica matemática (Pandas y Terciles)
│   └── ml_engine.py      # Modelos de Machine Learning (Random Forest)
│
├── views/                # Interfaces de usuario
│   └── console_view.py   # Formateo y despliegue de datos en terminal
│
└── controllers/          # Orquestadores
    └── app_controller.py # Conecta la vista de consola con los modelos