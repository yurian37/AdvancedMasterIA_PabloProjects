from langchain_ollama import OllamaLLM
from langchain_core.prompts import PromptTemplate

def probar_conexion_local():
    """
    Función simple para probar que Ollama y Llama 3 están funcionando.
    """
    print("Conectando con Llama 3 local a través de Ollama...")
    
    try:
        # Llamada a LLM (Ollama 3)
        llm = OllamaLLM(model="llama3", temperature=0.2) 
        
        # Le enviamos un mensaje de prueba
        respuesta = llm.invoke("Hola, eres un reclutador experto. ¿Qué es lo más importante en un CV? Responde en un párrafo corto.")
        
        print("\n--- Respuesta de Llama 3 ---")
        print(respuesta)
        print("----------------------------\n")
        print("¡Conexión exitosa! El modelo está listo para trabajar.")
        
    except Exception as e:
        print(f"\n[!] Error de conexión: {e}")
        print("[!] Asegúrate de haber instalado Ollama y ejecutado 'ollama run llama3' en tu terminal.")

# --- Zona de Pruebas ---
if __name__ == "__main__":
    probar_conexion_local()