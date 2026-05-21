from langchain_ollama import OllamaLLM
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field
from typing import List, Optional
import json

# 1. Definimos el esquema estricto con Pydantic
class OfertaEmpleoJSON(BaseModel):
    title: Optional[str] = Field(default=None, description="Título del puesto ofertado")
    seniority: Optional[str] = Field(default=None, description="Nivel de experiencia (ej. Junior, Mid, Senior)")
    location: Optional[str] = Field(default=None, description="Ubicación o modalidad (Remoto, Híbrido, etc.)")
    salary_range: Optional[str] = Field(default=None, description="Rango salarial si se menciona, sino null")
    must_have: List[str] = Field(default=[], description="Habilidades o requisitos estrictamente necesarios")
    nice_to_have: List[str] = Field(default=[], description="Habilidades deseables pero no obligatorias")
    years_experience: Optional[str] = Field(default=None, description="Años de experiencia solicitados")
    education: Optional[str] = Field(default=None, description="Educación formal requerida")
    description: Optional[str] = Field(default=None, description="Breve resumen descriptivo del puesto")
    # Campos de Auditoría
    realism_score: int = Field(default=0, description="Puntuación de 0 a 100 evaluando el realismo de la oferta")
    red_flags: List[str] = Field(default=[], description="Señales de alerta: años vs seniority, stack excesivo, etc.")

def auditar_y_extraer_oferta(texto_oferta: str) -> dict:
    """
    Toma el texto limpio de la oferta, lo procesa con Llama 3
    y devuelve un diccionario validado.
    """
    parser = JsonOutputParser(pydantic_object=OfertaEmpleoJSON)
    
    # CAMBIO CLAVE 1: Agregamos format="json" para forzar a Llama 3 a no usar texto conversacional
    llm = OllamaLLM(model="llama3", temperature=0.1, format="json")
    
    # CAMBIO CLAVE 2: Un prompt directo par formatear la json
    template_str = """
    Eres un auditor técnico y experto en Recursos Humanos. 
    Analiza la oferta de empleo y extrae la información clave.
    
    Reglas de Auditoría:
    - Asigna un 'realism_score' (0-100). Baja la nota si piden tecnologías excesivas para el sueldo/seniority, o si hay contradicciones.
    - Lista en 'red_flags' cualquier señal de alerta detectada.
    
    Texto de la oferta:
    {oferta}
    
    INSTRUCCIONES DE FORMATO CRÍTICAS:
    1. Responde ÚNICA Y EXCLUSIVAMENTE con un objeto JSON válido.
    2. NO incluyas saludos ni frases como "Here is the JSON".
    3. NO envuelvas el resultado en una clave "properties". Las claves (title, seniority, etc.) deben estar en la raíz del JSON.
    
    Esquema requerido:
    {format_instructions}
    """
    
    prompt = PromptTemplate(
        template=template_str,
        input_variables=["oferta"],
        partial_variables={"format_instructions": parser.get_format_instructions()},
    )
    
    cadena = prompt | llm | parser
    
    try:
        print("Analizando la oferta con Llama 3 en Modo JSON... (Esto puede tomar unos segundos)")
        resultado = cadena.invoke({"oferta": texto_oferta})
        return resultado
    except Exception as e:
        print(f"[!] Error procesando con el LLM: {e}")
        return None

# --- Zona de Pruebas ---
if __name__ == "__main__":
    # Un texto simulado con una clara "Red Flag" (Junior pidiendo 5 años y sueldo bajo)
    oferta_prueba = """
    Buscamos un Desarrollador Python Junior para unirse a nuestro equipo.
    Modalidad: 100% Presencial en Madrid.
    Requisitos indispensables: 5 años de experiencia en Python, Kubernetes, AWS, C++, Java, y arquitectura de microservicios.
    Deseable: Conocimientos en diseño gráfico.
    Salario: 18,000 - 20,000 euros brutos anuales.
    Educación: Ingeniero Informático colegiado.
    """
    
    resultado_json = auditar_y_extraer_oferta(oferta_prueba)
    
    if resultado_json:
        print("\n=== RESULTADO DE LA EXTRACCIÓN Y AUDITORÍA ===")
        print(json.dumps(resultado_json, indent=4, ensure_ascii=False))
        
        # Guardar como archivo para cumplir con los exportables del proyecto
        with open("oferta_procesada.json", "w", encoding="utf-8") as f:
            json.dump(resultado_json, f, indent=4, ensure_ascii=False)
        print("\n[+] Archivo 'oferta_procesada.json' generado con éxito.")