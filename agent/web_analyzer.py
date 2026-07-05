import requests
from bs4 import BeautifulSoup
import urllib3

# Deshabilitar advertencias de SSL no válidos (común en PYMEs locales)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def analyze_website(url):
    """
    Visita el sitio web y extrae información diagnóstica útil para el equipo comercial:
    - Estado de carga (si está activo o no)
    - Título del sitio
    - Metadescripción (para evaluar SEO)
    - Resumen de contenido (primeros 800 caracteres)
    - Si utiliza tecnologías como WordPress, Shopify o Wix (opcional/básico)
    """
    if not url:
        return {
            "has_website": False,
            "status": "No tiene",
            "title": "",
            "description": "",
            "summary": "La empresa no tiene un sitio web registrado.",
            "tech_detected": []
        }
        
    # Limpieza básica de URL
    if not url.startswith("http://") and not url.startswith("https://"):
        url = "https://" + url
        
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        # Timeout corto de 8 segundos para no bloquear el agente
        response = requests.get(url, headers=headers, timeout=8, verify=False)
        
        if response.status_code != 200:
            return {
                "has_website": True,
                "status": f"Error de carga (Código {response.status_code})",
                "title": "",
                "description": "",
                "summary": f"El sitio web existe pero devolvió un error de servidor {response.status_code}. ¡Oportunidad de mantenimiento!",
                "tech_detected": []
            }
            
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Extraer Título
        title = soup.title.string.strip() if soup.title else ""
        
        # Extraer Meta Descripción
        meta_desc = ""
        meta = soup.find('meta', attrs={'name': 'description'})
        if meta and meta.get('content'):
            meta_desc = meta.get('content').strip()
            
        # Extraer texto visible
        # Eliminar etiquetas script y style
        for script in soup(["script", "style"]):
            script.decompose()
            
        text = soup.get_text()
        # Limpiar espacios en blanco
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        clean_text = " ".join(chunk for chunk in chunks if chunk)
        summary = clean_text[:800] + "..." if len(clean_text) > 800 else clean_text
        
        # Detección tecnológica básica
        techs = []
        html_content = response.text.lower()
        if "wp-content" in html_content or "wordpress" in html_content:
            techs.append("WordPress")
        if "shopify" in html_content:
            techs.append("Shopify")
        if "wix.com" in html_content:
            techs.append("Wix")
        if "squarespace" in html_content:
            techs.append("Squarespace")
        if "blogger" in html_content or "blogspot" in html_content:
            techs.append("Blogspot")
            
        return {
            "has_website": True,
            "status": "Activo",
            "title": title,
            "description": meta_desc,
            "summary": summary,
            "tech_detected": techs
        }
        
    except requests.exceptions.Timeout:
        return {
            "has_website": True,
            "status": "Lento / Timeout",
            "title": "",
            "description": "",
            "summary": "El sitio web tardó demasiado en responder (Timeout). Posible problema de hosting o carga pesada. ¡Oportunidad comercial de Optimización!",
            "tech_detected": []
        }
    except Exception as e:
        return {
            "has_website": True,
            "status": f"Caído / Error de Conexión",
            "title": "",
            "description": "",
            "summary": f"No se pudo conectar al sitio web. Detalle del error: {str(e)[:100]}. Es posible que el dominio esté vencido o el servidor apagado. ¡Súper oportunidad comercial!",
            "tech_detected": []
        }
# Pruebas unitarias básicas
if __name__ == "__main__":
    print(analyze_website("https://www.dentisalud.com.co"))
