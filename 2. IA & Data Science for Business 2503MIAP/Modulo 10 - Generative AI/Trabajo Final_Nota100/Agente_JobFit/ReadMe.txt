====================================================================
               AGENTE JOBFIT - PROYECTO FINAL DE MÓDULO
====================================================================

# Descripción del Proyecto
Este proyecto consiste en el desarrollo de un Agente Inteligente para Auditoría de Ofertas y Adaptación de CV. El objetivo principal es construir un agente que reciba el enlace a una oferta de trabajo, audite el realismo de sus expectativas, y posteriormente extraiga y normalice la información clave para adaptar un CV a dicha oferta sin añadir información falsa.

Todo el procesamiento se realiza mediante modelos de lenguaje (LLMs) ejecutados en un entorno 100% local, garantizando la privacidad de los datos personales del candidato y aplicando estrictos "guardrails" de veracidad para bloquear afirmaciones sin evidencia.

---

# Arquitectura y Módulos
El sistema está dividido en módulos de responsabilidad única:
* scraper.py: Extrae y limpia el texto de la oferta web, con un sistema de fallback manual si la página bloquea la extracción.
* auditor.py: Utiliza Llama 3 para auditar la oferta, calculando un score de realismo (0-100) y detectando "red flags" (ej. años de experiencia vs. seniority). Extrae los datos en un JSON estructurado.
* parser_cv.py: Lee el CV original (.pdf, .docx, .txt) y lo normaliza a un esquema JSON consistente.
* matcher.py: Cruza los requisitos de la oferta con las evidencias del CV mediante Exact Match y Similitud Semántica (Embeddings locales con sentence-transformers). Genera un reporte de brechas (gaps).
* generador_cv.py: Redacta el nuevo contenido del CV reordenando bullets existentes e incluyendo un resumen alineado. Aplica la regla estricta de prohibido inventar skills o experiencias.
* creador_docx.py: Toma el JSON adaptado y exporta el resultado final en un documento .docx limpio.

---

# Requisitos Previos e Instalación (Reproducibilidad)
Para asegurar la reproducibilidad del proyecto, asegúrese de contar con lo siguiente:

1. Python 3.10 o superior.
2. Ollama instalado y corriendo localmente (descargar de ollama.com).
3. El modelo Llama 3 descargado en Ollama (ejecutar en terminal: `ollama run llama3`).

Instalación del entorno virtual y dependencias:
1. Abra una terminal en el directorio del proyecto.
2. Cree el entorno virtual: 
   $ python -m venv venv
3. Active el entorno:
   - Windows: $ venv\Scripts\activate
   - Mac/Linux: $ source venv/bin/activate
4. Instale las librerías necesarias:
   $ pip install requests beautifulsoup4 python-dotenv langchain langchain-ollama pydantic PyPDF2 python-docx sentence-transformers scikit-learn numpy gradio

---

# MODO 1: EJECUCIÓN POR TERMINAL (Flujo Automatizado)
El script `main.py` actúa como orquestador del flujo completo. Ideal para procesamientos rápidos en lote.

Instrucciones de uso:
1. Asegúrese de tener su CV original (ej. Mi_CV_Real.pdf) en la raíz del proyecto.
2. En la terminal con el entorno activado, ejecute:
   $ python main.py
3. El sistema le solicitará la URL de la oferta de trabajo. (Si la URL tiene bloqueos anti-scraping, simplemente presione Enter y el sistema activará el Fallback para que pegue el texto manualmente).
4. El sistema le pedirá confirmar el nombre de su archivo de CV.
5. El agente ejecutará los 6 pasos automáticamente, mostrando el progreso en consola.

Salidas generadas:
* oferta_procesada.json (Informe de auditoría y JSON estructurado).
* reporte_matching.json (Tabla de requisitos cumplidos y no cumplidos).
* CV_Adaptado_Final.docx (El currículum final adaptado).

---

# MODO 2: EJECUCIÓN CON INTERFAZ GRÁFICA (Gradio)
Para una experiencia visual e interactiva, el proyecto incluye una interfaz web local construida con Gradio.

Instrucciones de uso:
1. En la terminal con el entorno activado, ejecute:
   $ python app.py
2. Abra su navegador web en la dirección indicada en la consola (usualmente http://127.0.0.1:7860).

Uso de la Pestaña 1: Auditar Oferta
* Ingrese la URL de la oferta en el campo correspondiente o pegue el texto en el área de Fallback.
* Haga clic en "Auditar Oferta".
* El sistema devolverá en pantalla el Score de Realismo, las señales de alerta y el JSON estructurado de la oferta. (Se guardará automáticamente 'oferta_procesada.json' en el backend).

Uso de la Pestaña 2: Adaptar CV
* NOTA: Requiere haber ejecutado el paso 1 primero.
* Suba su CV original (.pdf, .docx o .txt) usando el botón de carga de archivos.
* Haga clic en "Generar CV Adaptado".
* El sistema procesará el matching semántico y generará el CV. Podrá leer una previsualización del nuevo resumen profesional y descargar directamente el archivo 'CV_Adaptado_Final.docx' generado.