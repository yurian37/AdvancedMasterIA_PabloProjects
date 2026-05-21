import json
from langchain_ollama import OllamaLLM
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field
from typing import List

# ==========================================
# 1. ESQUEMA DEL CV ADAPTADO
# ==========================================
class ExperienciaAdaptada(BaseModel):
    rol: str = Field(description="Título del puesto (idéntico al original)")
    fechas: str = Field(description="Fechas (idénticas al original)")
    logros_destacados: List[str] = Field(description="Logros originales, priorizando los que hacen match con la oferta")

class CVAdaptado(BaseModel):
    resumen_profesional: str = Field(description="Un párrafo nuevo (máx 4 líneas) que conecte el perfil del candidato con la oferta, basado SOLO en hechos reales del CV.")
    experiencia: List[ExperienciaAdaptada] = Field(description="Experiencia laboral reordenada/filtrada")
    skills_destacadas: List[str] = Field(description="Skills reales del candidato que hacen match con la oferta")

# ==========================================
# 2. FUNCIÓN DE GENERACIÓN
# ==========================================
def generar_cv_adaptado():
    list_files=[]
    # 1. Cargar los datos
    try:
        with open('cv_procesado.json', 'r', encoding='utf-8') as f:
            cv_original = json.load(f)
            list_files.append('cv_procesado.json')
        with open('reporte_matching.json', 'r', encoding='utf-8') as f:
            reporte = json.load(f)
            list_files.append('reporte_matching.json')
        with open('oferta_procesada.json', 'r', encoding='utf-8') as f:
            oferta = json.load(f)
            list_files.append('oferta_procesada.json')
    except FileNotFoundError:
        print(list_files)
        print("[!] Error: Faltan archivos JSON de los días anteriores.")
        return None

    parser = JsonOutputParser(pydantic_object=CVAdaptado)
    
    # Llama 3 en modo JSON, temperatura 0.1 para evitar alucinaciones. Temp va de 0 a 1, entre mas cercano a 1, mas empieza a crear sin informacion previa dada
    llm = OllamaLLM(model="llama3", temperature=0.1, format="json")
    
    template_str = """
    Eres un experto en redacción de CVs. Tu objetivo es adaptar el CV de un candidato para una oferta específica.
    
    REGLAS ESTRICTAS DE VERACIDAD (GUARDRAILS):
    1. PROHIBIDO INVENTAR: No puedes añadir ninguna habilidad, tecnología, año de experiencia o logro que no esté explícitamente en el "CV Original".
    2. Usa el "Reporte de Matching" para saber qué destacar en el resumen y qué poner primero en las listas.
    3. Si la oferta pide algo que está marcado como GAP en el reporte, IGNÓRALO. No lo incluyas en el CV adaptado.
    
    DATOS DE ENTRADA:
    --- OFERTA ---
    {oferta}
    
    --- REPORTE DE MATCHING (Lo que cumple y los Gaps) ---
    {reporte}
    
    --- CV ORIGINAL (La única fuente de verdad) ---
    {cv}
    
    INSTRUCCIONES DE FORMATO:
    {format_instructions}
    Responde únicamente con el JSON válido.
    """
    
    prompt = PromptTemplate(
        template=template_str,
        input_variables=["oferta", "reporte", "cv"],
        partial_variables={"format_instructions": parser.get_format_instructions()},
    )
    
    cadena = prompt | llm | parser
    
    try:
        print("Redactando el CV adaptado con Llama 3... (Asegurando que no haya mentiras)")
        resultado = cadena.invoke({
            "oferta": json.dumps(oferta, ensure_ascii=False),
            "reporte": json.dumps(reporte, ensure_ascii=False),
            "cv": json.dumps(cv_original, ensure_ascii=False)
        })
        return resultado
    except Exception as e:
        print(f"[!] Error generando el CV: {e}")
        return None

# --- Zona de Pruebas ---
if __name__ == "__main__":
    cv_final = generar_cv_adaptado()
    
    if cv_final:
        print("\n=== CV ADAPTADO GENERADO EXITOSAMENTE ===")
        print(json.dumps(cv_final, indent=4, ensure_ascii=False))
        
        with open("cv_adaptado_contenido.json", "w", encoding="utf-8") as f:
            json.dump(cv_final, f, indent=4, ensure_ascii=False)
        print("\n[+] Contenido guardado en 'cv_adaptado_contenido.json'")