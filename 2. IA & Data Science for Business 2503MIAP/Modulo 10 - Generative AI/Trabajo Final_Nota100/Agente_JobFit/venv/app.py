import gradio as gr
import json
import os
import scraper, auditor, parser_cv, matcher, generador_cv, creador_docx

def auditar_oferta_ui(url, texto_manual):
    """Lógica para la Pestaña 1: Auditoría [cite: 35]"""
    texto = scraper.obtener_texto_oferta(url=url, texto_manual=texto_manual)
    if not texto:
        return "Error al extraer texto.", None
    
    resultado = auditor.auditar_y_extraer_oferta(texto)
    if resultado:
        # Guardar para la pestaña 2
        with open('oferta_procesada.json', 'w', encoding='utf-8') as f:
            json.dump(resultado, f, indent=4, ensure_ascii=False)
        
        score = resultado.get('realism_score', 0)
        señales = "\n".join(resultado.get('red_flags', ["Ninguna señal de alerta."]))
        json_str = json.dumps(resultado, indent=2, ensure_ascii=False)
        return f"Score de Realismo: {score}/100\n\nSeñales de alerta:\n{señales}", json_str
    return "Error en la auditoría con Llama 3.", None

def adaptar_cv_ui(archivo_cv):
    """Lógica para la Pestaña 2: Adaptar CV"""
    if not os.path.exists('oferta_procesada.json'):
        return "⚠️ Primero debes auditar una oferta en la Pestaña 1.", None
        
    # 1. Parsear CV
    texto_cv = parser_cv.leer_cv_bruto(archivo_cv.name)
    cv_json = parser_cv.parsear_cv_a_json(texto_cv)
    with open('cv_procesado.json', 'w', encoding='utf-8') as f:
        json.dump(cv_json, f, indent=4, ensure_ascii=False)
        
    # 2. Matching
    with open('oferta_procesada.json', 'r', encoding='utf-8') as f:
        oferta_json = json.load(f)
    reporte = matcher.evaluar_matching(oferta_json, cv_json)
    with open('reporte_matching.json', 'w', encoding='utf-8') as f:
        json.dump(reporte, f, indent=4, ensure_ascii=False)
        
    # 3. Generar
    cv_adaptado = generador_cv.generar_cv_adaptado()
    with open('cv_adaptado_contenido.json', 'w', encoding='utf-8') as f:
        json.dump(cv_adaptado, f, indent=4, ensure_ascii=False)
        
    # 4. Crear DOCX
    creador_docx.crear_docx_cv()
    
    preview = f"Adaptación completa.\nResumen generado:\n{cv_adaptado.get('resumen_profesional', '')}"
    return preview, "CV_Adaptado_Final.docx"

# --- DISEÑO DE LA INTERFAZ GRADIO ---
with gr.Blocks(theme=gr.themes.Soft()) as demo:
    gr.Markdown("# 🚀 Agente JobFit - Auditoría y Adaptación de CV")
    
    with gr.Tab("1. Auditar Oferta"):
        gr.Markdown("Ingresa la URL de la oferta o pega el texto directamente.")
        url_input = gr.Textbox(label="URL de la Oferta")
        texto_input = gr.Textbox(label="Texto Manual (Fallback)", lines=5)
        btn_auditar = gr.Button("Auditar Oferta", variant="primary")
        
        out_analisis = gr.Textbox(label="Análisis de Realismo (Score y Señales)", lines=4)
        out_json = gr.JSON(label="JSON Estructurado de la Oferta")
        
        btn_auditar.click(auditar_oferta_ui, inputs=[url_input, texto_input], outputs=[out_analisis, out_json])
        
    with gr.Tab("2. Adaptar CV"):
        gr.Markdown("Sube tu CV en formato PDF, DOCX o TXT para adaptarlo a la oferta auditada.")
        cv_input = gr.File(label="Sube tu CV Original")
        btn_adaptar = gr.Button("Generar CV Adaptado", variant="primary")
        
        out_preview = gr.Textbox(label="Previsualización del Resumen", lines=5)
        out_file = gr.File(label="Descargar CV Adaptado (.docx)")
        
        btn_adaptar.click(adaptar_cv_ui, inputs=[cv_input], outputs=[out_preview, out_file])

if __name__ == "__main__":
    print("Iniciando servidor de la interfaz gráfica...")
    demo.launch()