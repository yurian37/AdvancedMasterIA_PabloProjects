import os
import json
import PyPDF2
import docx
from langchain_ollama import OllamaLLM
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field
from typing import List, Optional

# ==========================================
# 1. LECTURA DE ARCHIVOS (PDF, DOCX, TXT)
# ==========================================

def extraer_texto_pdf(ruta_archivo: str) -> str:
    texto = ""
    with open(ruta_archivo, 'rb') as archivo:
        lector = PyPDF2.PdfReader(archivo)
        for pagina in lector.pages:
            texto += pagina.extract_text() + "\n"
    return texto

def extraer_texto_docx(ruta_archivo: str) -> str:
    doc = docx.Document(ruta_archivo)
    return "\n".join([parrafo.text for parrafo in doc.paragraphs])

def extraer_texto_txt(ruta_archivo: str) -> str:
    with open(ruta_archivo, 'r', encoding='utf-8') as archivo:
        return archivo.read()

def leer_cv_bruto(ruta_archivo: str) -> str:
    """Detecta la extensión y usa la función adecuada."""
    _, extension = os.path.splitext(ruta_archivo.lower())
    
    if extension == '.pdf':
        return extraer_texto_pdf(ruta_archivo)
    elif extension == '.docx':
        return extraer_texto_docx(ruta_archivo)
    elif extension == '.txt':
        return extraer_texto_txt(ruta_archivo)
    else:
        raise ValueError("Formato no soportado. Usa .pdf, .docx o .txt")

# ==========================================
# 2. ESQUEMA PYDANTIC PARA EL CV
# ==========================================

class Experiencia(BaseModel):
    rol: str = Field(description="Título del puesto o rol")
    fechas: str = Field(description="Periodo de tiempo trabajado")
    logros: List[str] = Field(description="Lista de logros o responsabilidades clave")

class Educacion(BaseModel):
    titulo: str = Field(description="Título obtenido o en curso")
    institucion: str = Field(description="Nombre de la universidad o institución")
    fechas: Optional[str] = Field(default=None, description="Fechas de estudio")

class Proyecto(BaseModel):
    nombre: str = Field(description="Nombre del proyecto")
    descripcion: str = Field(description="Breve descripción de lo que se hizo o las tecnologías usadas")

class CVJSON(BaseModel):
    experiencia: List[Experiencia] = Field(default=[], description="Historial laboral")
    educacion: List[Educacion] = Field(default=[], description="Historial académico")
    skills: List[str] = Field(default=[], description="Lista de habilidades técnicas y blandas")
    proyectos: List[Proyecto] = Field(default=[], description="Proyectos destacados")

# ==========================================
# 3. PROCESAMIENTO CON LLM
# ==========================================

def parsear_cv_a_json(texto_cv: str) -> dict:
    """Toma el texto bruto del CV y lo estructura en JSON usando Llama 3."""
    parser = JsonOutputParser(pydantic_object=CVJSON)
    
    # Usamos format="json" tal como aprendimos para evitar errores de parseo
    llm = OllamaLLM(model="llama3", temperature=0.1, format="json")
    
    template_str = """
    Eres un experto analizador de currículums (CV). 
    Tu tarea es extraer la información del siguiente texto de un CV y estructurarla en el formato JSON solicitado.
    
    Texto del CV:
    {cv_texto}
    
    INSTRUCCIONES CRÍTICAS:
    1. Responde ÚNICA Y EXCLUSIVAMENTE con un objeto JSON válido.
    2. NO inventes información. Si una sección no existe en el texto (ej. no hay proyectos), devuelve una lista vacía [].
    3. NO envuelvas el resultado en una clave "properties".
    
    Esquema requerido:
    {format_instructions}
    """
    
    prompt = PromptTemplate(
        template=template_str,
        input_variables=["cv_texto"],
        partial_variables={"format_instructions": parser.get_format_instructions()},
    )
    
    cadena = prompt | llm | parser
    
    try:
        print("Estructurando el CV con Llama 3... (Esto puede tomar unos segundos)")
        resultado = cadena.invoke({"cv_texto": texto_cv})
        return resultado
    except Exception as e:
        print(f"[!] Error procesando el CV: {e}")
        return None

# --- Zona de Pruebas ---
if __name__ == "__main__":
    # Para la prueba, crearemos un archivo txt temporal
    cv_prueba = """
    Juan Pérez - Desarrollador Backend
    
    EXPERIENCIA:
    - Ingeniero de Software en TechCorp (Enero 2021 - Presente)
      * Desarrollé APIs REST con Python y FastAPI.
      * Reduje el tiempo de carga de la base de datos en un 30%.
    
    EDUCACIÓN:
    - Grado en Ingeniería Informática, Universidad Nacional (2016 - 2020)
    
    SKILLS:
    Python, SQL, Docker, Git, AWS.
    
    PROYECTOS:
    - Sistema de Gestión de Inventario: Creado con Django y PostgreSQL.
    """
    
    with open("cv_temporal.txt", "w", encoding="utf-8") as f:
        f.write(cv_prueba)
        
    print("Leyendo archivo...")
    #texto_bruto = leer_cv_bruto("cv_temporal.txt")
    texto_bruto = leer_cv_bruto("CV_PabloValenciano.pdf")
    resultado_cv = parsear_cv_a_json(texto_bruto)
    
    if resultado_cv:
        print("\n=== CV ESTRUCTURADO EN JSON ===")
        print(json.dumps(resultado_cv, indent=4, ensure_ascii=False))
        
        with open("cv_procesado.json", "w", encoding="utf-8") as f:
            json.dump(resultado_cv, f, indent=4, ensure_ascii=False)
        print("\n[+] Archivo 'cv_procesado.json' generado con éxito.")
        
    # Limpiamos el archivo temporal
    if os.path.exists("cv_temporal.txt"):
        os.remove("cv_temporal.txt")