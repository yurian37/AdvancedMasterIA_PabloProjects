import json
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

def cargar_datos():
    """Carga los JSONs generados en los días anteriores."""
    try:
        with open('oferta_procesada.json', 'r', encoding='utf-8') as f:
            oferta = json.load(f)
        with open('cv_procesado.json', 'r', encoding='utf-8') as f:
            cv = json.load(f)
        return oferta, cv
    except FileNotFoundError:
        print("[!] Error: Asegúrate de tener 'oferta_procesada.json' y 'cv_procesado.json' en la misma carpeta.")
        return None, None

def extraer_evidencias_cv(cv: dict) -> list:
    """
    Convierte todo el CV estructurado en una lista plana de 'evidencias' (frases)
    para que el modelo de embeddings pueda compararlas.
    """
    evidencias = []
    
    # Extraer Skills (para Exact Match y semántica)
    if 'skills' in cv:
        evidencias.extend(cv['skills'])
        
    # Extraer Logros de la experiencia
    if 'experiencia' in cv:
        for exp in cv['experiencia']:
            for logro in exp.get('logros', []):
                evidencias.append(f"{exp['rol']}: {logro}")
                
    # Extraer descripciones de proyectos
    if 'proyectos' in cv:
        for proy in cv['proyectos']:
            evidencias.append(f"Proyecto {proy['nombre']}: {proy['descripcion']}")
            
    return evidencias

def evaluar_matching(oferta: dict, cv: dict, umbral_similitud=0.55):
    """
    Compara los requisitos de la oferta con las evidencias del CV.
    Umbral_similitud dicta qué tan estricto es el modelo semántico (0.55 es un buen punto medio).
    """
    print("Cargando modelo de Embeddings local (all-MiniLM-L6-v2)...")
    # Este modelo es súper rápido, ligero y recomendado para sentence-transformers
    modelo_emb = SentenceTransformer('all-MiniLM-L6-v2')
    
    evidencias_cv = extraer_evidencias_cv(cv)
    skills_cv_lower = [s.lower() for s in cv.get('skills', [])]
    
    # Pre-calculamos los embeddings de todo el CV de una sola vez para que sea rápido
    embeddings_cv = modelo_emb.encode(evidencias_cv)
    
    reporte = {
        "cumplidos": [],
        "gaps": []
    }
    
    # Unimos los must_have y nice_to_have para evaluarlos todos
    requisitos = oferta.get('must_have', []) + oferta.get('nice_to_have', [])
    
    print("\nIniciando evaluación de Requisitos vs Evidencias...\n")
    
    for req in requisitos:
        req_lower = req.lower()
        match_encontrado = False
        
        # 1. Intento de EXACT MATCH
        if req_lower in skills_cv_lower:
            reporte["cumplidos"].append({
                "requisito": req,
                "tipo_match": "Exact Match",
                "evidencia": f"Encontrado en sección Skills: {req}"
            })
            match_encontrado = True
            continue # Pasamos al siguiente requisito
            
        # 2. Intento de SIMILITUD SEMÁNTICA (Embeddings)
        # Convertimos el requisito en números (vectores)
        req_emb = modelo_emb.encode([req])
        
        # Comparamos el requisito contra TODAS las evidencias del CV
        similitudes = cosine_similarity(req_emb, embeddings_cv)[0]
        
        # Buscamos la puntuación más alta
        indice_mejor_match = np.argmax(similitudes)
        mejor_puntuacion = similitudes[indice_mejor_match]
        
        if mejor_puntuacion >= umbral_similitud:
            reporte["cumplidos"].append({
                "requisito": req,
                "tipo_match": f"Similitud Semántica ({mejor_puntuacion:.2f})",
                "evidencia": evidencias_cv[indice_mejor_match]
            })
            match_encontrado = True
            
        # 3. Si no pasó ni Exact Match ni Similitud, es un GAP
        if not match_encontrado:
            reporte["gaps"].append({
                "requisito": req,
                "razon": "No se encontró evidencia suficiente en el CV original."
            })
            
    return reporte

# --- Zona de Pruebas ---
if __name__ == "__main__":
    oferta_json, cv_json = cargar_datos()
    
    if oferta_json and cv_json:
        reporte_final = evaluar_matching(oferta_json, cv_json)
        
        print("=== REQUISITOS CUMPLIDOS ===")
        for item in reporte_final["cumplidos"]:
            print(f"[✓] {item['requisito']}")
            print(f"    -> Método: {item['tipo_match']}")
            print(f"    -> Evidencia: {item['evidencia']}\n")
            
        print("=== GAPS (Faltantes) ===")
        for item in reporte_final["gaps"]:
            print(f"[X] {item['requisito']}")
            print(f"    -> Razón: {item['razon']}\n")
            
        # Guardamos el reporte para usarlo mañana al generar el DOCX
        with open("reporte_matching.json", "w", encoding="utf-8") as f:
            json.dump(reporte_final, f, indent=4, ensure_ascii=False)
        print("[+] Reporte guardado como 'reporte_matching.json'")