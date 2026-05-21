import requests
from bs4 import BeautifulSoup
import re

def limpiar_texto_para_llm(texto_bruto):
    """
    Toma el texto extraído y elimina espacios y saltos de línea excesivos
    para ahorrar tokens y mejorar la lectura del LLM.
    """
    if not texto_bruto:
        return ""
    
    # 1. Reemplazar 3 o más saltos de línea por solo 2 (para mantener párrafos)
    texto_limpio = re.sub(r'\n{3,}', '\n\n', texto_bruto)
    
    # 2. Reemplazar múltiples espacios en blanco o tabulaciones por un solo espacio
    texto_limpio = re.sub(r'[ \t]+', ' ', texto_limpio)
    
    return texto_limpio.strip()

def obtener_texto_oferta(url=None, texto_manual=None):
    """
    Obtiene el texto de una oferta de trabajo desde una URL.
    Si la URL falla o está protegida, usa el texto manual como fallback.
    """
    # 1. Condición de Fallback directo
    if texto_manual:
        print("Usando texto manual (Fallback)...")
        return texto_manual.strip()
    
    if not url:
        return "Error: Debes proporcionar una URL o el texto manual."

    # 2. Intento de Scraping
    try:
        # Usamos un User-Agent para simular un navegador y evitar bloqueos básicos
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        print(f"Intentando extraer datos de: {url}")
        
        # Añadimos un timeout para manejar respuestas lentas
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status() # Lanza una excepción si hay un error HTTP (ej. 404, 403)
        
        # 3. Limpieza del HTML
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Eliminamos scripts y estilos que solo ensucian el texto
        for script in soup(["script", "style", "noscript"]):
            script.extract()
            
        # Extraemos solo el texto visible
        texto_limpio = soup.get_text(separator='\n', strip=True)
        print("¡Scraping exitoso!")
        return texto_limpio
        
    except requests.exceptions.RequestException as e:
        print(f"\n[!] Error al intentar hacer scraping: {e}")
        print("[!] La página podría estar bloqueando bots. Por favor, usa la opción 'texto_manual' (Fallback).\n")
        return None

# --- Zona de Pruebas ---
if __name__ == "__main__":
    # Prueba simulando un texto muy sucio extraído de una web
    texto_sucio = """
    Desarrollador Python         Senior
    
    
    
    Requisitos:
    - 5 años de experiencia           en Python.
    - Docker.
    
    
    
    Beneficios:
    - Seguro médico.
    """
    
    print("--- Texto Original (Sucio) ---")
    print(repr(texto_sucio)) # repr() muestra los caracteres invisibles como \n
    
    texto_procesado = limpiar_texto_para_llm(texto_sucio)
    print("\n--- Texto Limpio para el LLM ---")
    print(repr(texto_procesado))