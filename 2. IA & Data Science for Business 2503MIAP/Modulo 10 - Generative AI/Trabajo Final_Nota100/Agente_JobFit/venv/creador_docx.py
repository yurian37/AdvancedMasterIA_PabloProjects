import json
from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT

def crear_docx_cv():
    """
    Lee el JSON del CV adaptado y genera un archivo .docx bien formateado.
    Generación del documento solo con dato real
    """
    # 1. Cargar los datos generados en el Día 7
    try:
        with open('cv_adaptado_contenido.json', 'r', encoding='utf-8') as f:
            cv = json.load(f)
    except FileNotFoundError:
        print("[!] Error: No se encontró 'cv_adaptado_contenido.json'. Ejecuta el Día 7 primero.")
        return

    # 2. Inicializar el documento de Word
    doc = Document()
    
    # --- Encabezado ---
    titulo = doc.add_heading('Curriculum Vitae Adaptado', 0)
    titulo.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
    
    # --- Resumen Profesional ---
    doc.add_heading('Resumen Profesional', level=1)
    p_resumen = doc.add_paragraph(cv.get('resumen_profesional', ''))
    p_resumen.alignment = WD_PARAGRAPH_ALIGNMENT.JUSTIFY
    
    # --- Habilidades (Skills) ---
    doc.add_heading('Habilidades Destacadas', level=1)
    skills = cv.get('skills_destacadas', [])
    if skills:
        # Unimos las skills con comas para que ocupe menos espacio
        doc.add_paragraph(', '.join(skills))
    else:
        doc.add_paragraph('No se especificaron habilidades.')
    
    # --- Experiencia Laboral ---
    doc.add_heading('Experiencia Laboral', level=1)
    experiencias = cv.get('experiencia', [])
    
    if experiencias:
        for exp in experiencias:
            # Crear un párrafo para el Rol y la Fecha
            p_exp = doc.add_paragraph()
            p_exp.add_run(exp.get('rol', 'Rol no especificado')).bold = True
            p_exp.add_run(f" | {exp.get('fechas', 'Fechas no especificadas')}").italic = True
            
            # Agregar los logros como viñetas (bullets)
            for logro in exp.get('logros_destacados', []):
                doc.add_paragraph(logro, style='List Bullet')
    else:
        doc.add_paragraph('No se especificó experiencia laboral.')
            
    # 3. Guardar el documento final
    nombre_archivo = 'CV_Adaptado_Final.docx'
    doc.save(nombre_archivo)
    print(f"\n[+] ¡Éxito! El currículum se ha guardado correctamente como '{nombre_archivo}'.")

# --- Zona de Pruebas ---
if __name__ == "__main__":
    print("Generando el documento de Word...")
    crear_docx_cv()