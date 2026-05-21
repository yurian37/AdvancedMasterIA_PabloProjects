import os
import json
import time

import scraper
import auditor
import parser_cv
import matcher
import generador_cv
import creador_docx

def guardar_json(datos, nombre_archivo):
    """Función auxiliar para guardar los pasos intermedios."""
    with open(nombre_archivo, 'w', encoding='utf-8') as f:
        json.dump(datos, f, indent=4, ensure_ascii=False)
    print(f"[Archivo generado] -> {nombre_archivo}")

def main():
    print("=================================================")
    print("   AGENTE JOBFIT - AUDITOR Y ADAPTADOR DE CV")
    print("=================================================")

    # 1. INPUTS DEL USUARIO
    url_oferta = input("\nIngrese la URL de la oferta de trabajo (o deje vacío para pegar texto): ").strip()
    
    # Busca automáticamente un PDF en la carpeta si no se especifica uno
    archivo_cv = input("Archivo ubicado en .venv (Local): ")
    #archivo_cv = "CV_PabloValenciano.pdf"
    if not os.path.exists(archivo_cv):
        archivo_cv = input(f"No encontré '{archivo_cv}'. Ingrese el nombre de su archivo de CV (ej. cv.pdf): ").strip()
    
    if not os.path.exists(archivo_cv):
        print(f"[!] Error crítico: No se encuentra el archivo de CV: {archivo_cv}")
        return

    # ---------------------------------------------------------
    # PASO 1: SCRAPING Y LIMPIEZA 
    # ---------------------------------------------------------
    print("\n[1/6] Obteniendo información de la oferta...")
    texto_manual = None
    if not url_oferta:
        print("--- Modo Texto Manual ---")
        print("Pegue el texto de la oferta y presione Ctrl+Z (Windows) o Ctrl+D (Mac/Linux) y luego Enter para finalizar:")
        import sys
        texto_manual = sys.stdin.read()
    
    texto_oferta = scraper.obtener_texto_oferta(url=url_oferta, texto_manual=texto_manual)
    
    if not texto_oferta:
        print("[!] No se pudo obtener el texto de la oferta. Abortando.")
        return

    # ---------------------------------------------------------
    # PASO 2: AUDITORÍA Y EXTRACCIÓN (LLM) 
    # ---------------------------------------------------------
    print("\n[2/6] Auditando oferta y extrayendo datos (Llama 3)...")
    oferta_json = auditor.auditar_y_extraer_oferta(texto_oferta)
    
    if not oferta_json:
        print("[!] Falló la auditoría de la oferta.")
        return
    
    # Guardamos el JSON intermedio para que los siguientes pasos lo lean
    guardar_json(oferta_json, 'oferta_procesada.json')
    
    print(f"   >>> Score de Realismo: {oferta_json.get('realism_score', 0)}/100")
    if oferta_json.get('red_flags'):
        print(f"   >>> Red Flags: {oferta_json['red_flags']}")

    # ---------------------------------------------------------
    # PASO 3: PARSEO DEL CV (LLM) 
    # ---------------------------------------------------------
    print(f"\n[3/6] Analizando tu CV ({archivo_cv})...")
    texto_cv_bruto = parser_cv.leer_cv_bruto(archivo_cv)
    cv_json = parser_cv.parsear_cv_a_json(texto_cv_bruto)
    
    if not cv_json:
        print("[!] Falló el análisis del CV.")
        return
        
    guardar_json(cv_json, 'cv_procesado.json')

    # ---------------------------------------------------------
    # PASO 4: MATCHING (Embeddings + Exact) 
    # ---------------------------------------------------------
    print("\n[4/6] Realizando Matching Semántico...")
    reporte_matching = matcher.evaluar_matching(oferta_json, cv_json)
    
    guardar_json(reporte_matching, 'reporte_matching.json')
    
    num_cumplidos = len(reporte_matching['cumplidos'])
    num_gaps = len(reporte_matching['gaps'])
    print(f"   >>> Requisitos cumplidos: {num_cumplidos}")
    print(f"   >>> Gaps detectados: {num_gaps}")

    # ---------------------------------------------------------
    # PASO 5: GENERACIÓN DE CONTENIDO (LLM con Guardrails)
    # ---------------------------------------------------------
    print("\n[5/6] Redactando CV adaptado (Sin inventar datos)...")
    # Nota: El generador lee los archivos JSON que acabamos de guardar
    cv_adaptado_json = generador_cv.generar_cv_adaptado()
    
    if not cv_adaptado_json:
        print("[!] Falló la redacción del CV.")
        return
        
    guardar_json(cv_adaptado_json, 'cv_adaptado_contenido.json')

    # ---------------------------------------------------------
    # PASO 6: CREACIÓN DEL DOCX 
    # ---------------------------------------------------------
    print("\n[6/6] Generando archivo Word final...")
    creador_docx.crear_docx_cv()
    
    print("\n=================================================")
    print("   ¡PROCESO COMPLETADO CON ÉXITO!")
    print("=================================================")
    print("Archivos entregables generados:")
    print("1. oferta_procesada.json (Auditoría)")
    print("2. reporte_matching.json (Tabla de requisitos)")
    print("3. CV_Adaptado_Final.docx (Tu CV listo)")

# --- Zona de Ejecucción ---
if __name__ == "__main__":
    main()