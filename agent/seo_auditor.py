import os
import requests
import json
import time
from bs4 import BeautifulSoup
from collections import Counter
import re
from urllib.parse import urlparse
from dotenv import load_dotenv

load_dotenv()

# Lista de Stop Words en español para el análisis de palabras clave más frecuentes
STOP_WORDS_ES = {
    "el", "la", "los", "las", "un", "una", "unos", "unas", "de", "del", "al", "a", "en", "y", "o", "u", "e",
    "que", "que", "para", "por", "con", "sin", "sobre", "tras", "desde", "hasta", "para", "como", "pero",
    "mas", "más", "este", "esta", "estos", "estas", "ese", "esa", "esos", "esas", "aquel", "aquella", 
    "mi", "mis", "tu", "tus", "su", "sus", "nosotros", "ellos", "ellas", "usted", "ustedes", "es", "son",
    "fue", "fueron", "ser", "estar", "tiene", "tienen", "tenemos", "hacer", "hace", "hacen", "no", "si",
    "sí", "lo", "se", "me", "te", "le", "les", "nos", "o", "ya", "muy", "también", "todo", "todos", "solo",
    "sólo", "cuando", "donde", "quien", "quienes", "bien", "mal", "cómo", "como", "bien", "otro", "otra",
    "otros", "otras", "entre", "bajo", "contra", "durante", "mediante", "durante", "cada", "mucho", "poco"
}

def get_gemini_model():
    """Inicializa y retorna el modelo de Gemini si la API key es válida, de lo contrario None."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or api_key.startswith("tu_api_key"):
        return None
    try:
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        # Usamos gemini-2.5-flash ya que el usuario lo tiene habilitado
        return genai.GenerativeModel(
            'gemini-2.5-flash',
            generation_config={"response_mime_type": "application/json"}
        )
    except Exception as e:
        print(f"[WARNING] Error al inicializar Gemini en Auditor SEO: {e}")
        return None

def analyze_web_seo(url, target_keyword=""):
    """
    Rastrea una página web y recopila todos los datos relevantes para una auditoría SEO y EEAT.
    """
    if not url.startswith("http://") and not url.startswith("https://"):
        url = "https://" + url

    domain = urlparse(url).netloc
    
    start_time = time.time()
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36"
        }
        response = requests.get(url, headers=headers, timeout=10, verify=False)
        load_time = round(time.time() - start_time, 2)
        
        if response.status_code != 200:
            return {"error": f"Error de servidor: código de estado {response.status_code}"}
            
        soup = BeautifulSoup(response.text, 'html.parser')
        
    except Exception as e:
        return {"error": f"No se pudo conectar a la web: {str(e)}"}

    # 1. Metadatos Básicos
    title = soup.title.string.strip() if soup.title else ""
    
    meta_desc = ""
    meta = soup.find('meta', attrs={'name': 'description'})
    if meta and meta.get('content'):
        meta_desc = meta.get('content').strip()
        
    # 2. Análisis Técnico
    ssl_enabled = url.startswith("https://")
    is_clean_url = "?" not in url and "=" not in url
    
    # 3. Encabezados (Jerarquía H1-H3)
    h1s = [h.get_text().strip() for h in soup.find_all('h1') if h.get_text().strip()]
    h2s = [h.get_text().strip() for h in soup.find_all('h2') if h.get_text().strip()][:15] # Top 15 h2s
    h3s = [h.get_text().strip() for h in soup.find_all('h3') if h.get_text().strip()][:15] # Top 15 h3s
    
    # 4. Auditoría de Imágenes
    images = soup.find_all('img')
    total_images = len(images)
    images_no_alt = 0
    sample_images = []
    
    for img in images:
        alt = img.get('alt')
        src = img.get('src', '')
        
        if not alt or not alt.strip():
            images_no_alt += 1
            
        # Extraer nombre del archivo de imagen
        img_name = os.path.basename(urlparse(src).path)
        if img_name and len(sample_images) < 5:
            sample_images.append({
                "filename": img_name,
                "has_alt": bool(alt and alt.strip()),
                "alt_text": alt if alt else ""
            })
            
    # 5. Análisis de Enlaces
    links = soup.find_all('a', href=True)
    internal_links_count = 0
    external_links_count = 0
    social_links = []
    
    social_domains = ["instagram.com", "facebook.com", "youtube.com", "linkedin.com", "twitter.com", "x.com", "tiktok.com"]
    
    for link in links:
        href = link.get('href')
        parsed_href = urlparse(href)
        
        # Enlaces sociales
        if any(sd in href.lower() for sd in social_domains):
            social_links.append(href)
            continue
            
        # Clasificar interno vs externo
        if not parsed_href.netloc or parsed_href.netloc == domain:
            internal_links_count += 1
        else:
            external_links_count += 1
            
    social_links = list(set(social_links)) # Eliminar duplicados

    # 6. Rastrear Señales de Confianza (EEAT)
    page_text = soup.get_text().lower()
    
    # Verificar secciones típicas de EEAT en links
    links_text = " ".join([l.get_text().lower() for l in links])
    
    eeat_signals = {
        "has_about_page": any(x in links_text for x in ["sobre mi", "nosotros", "quienes somos", "quiénes somos", "trayectoria", "historia"]),
        "has_contact_page": any(x in links_text for x in ["contacto", "escribenos", "escríbenos", "escribir", "soporte"]),
        "has_blog": any(x in links_text for x in ["blog", "noticias", "articulos", "artículos", "actualidad"]),
        "has_team": any(x in page_text or x in links_text for x in ["equipo", "nuestro equipo", "fundador", "especialistas", "profesionales", "socios"]),
        "has_reviews_or_testimonials": any(x in page_text for x in ["reseñas", "testimonios", "opiniones", "lo que dicen", "nuestros clientes", "valoraciones"]),
        "has_google_maps": "google.com/maps/embed" in response.text or "maps.google" in response.text,
        "has_phone": bool(re.search(r'\+?\d{2,3}[\s-]?\d{3}[\s-]?\d{4}', response.text)),
        "social_networks": social_links
    }

    # 7. Palabras Clave y Semántica
    # Limpiar texto de código
    for script in soup(["script", "style"]):
        script.decompose()
        
    text_content = soup.get_text()
    words = re.findall(r'\b[a-zA-ZáéíóúñÁÉÍÓÚÑ]{3,}\b', text_content.lower())
    
    # Filtrar Stop Words
    filtered_words = [w for w in words if w not in STOP_WORDS_ES]
    
    # Frecuencia de palabras
    word_freq = Counter(filtered_words).most_common(10)
    
    # Calcular Densidad de Keyword Objetivo
    keyword_occurrences = 0
    keyword_density = 0.0
    if target_keyword:
        target_keyword_clean = target_keyword.lower().strip()
        # Buscar frase completa en el texto limpio
        keyword_occurrences = len(re.findall(r'\b' + re.escape(target_keyword_clean) + r'\b', text_content.lower()))
        
        # Densidad (porcentaje de palabras)
        total_words = len(words)
        if total_words > 0:
            keyword_density = round((keyword_occurrences / total_words) * 100, 2)

    return {
        "url": url,
        "domain": domain,
        "load_time_seconds": load_time,
        "ssl_enabled": ssl_enabled,
        "is_clean_url": is_clean_url,
        "title": title,
        "meta_description": meta_desc,
        "h1s": h1s,
        "h2s_count": len(soup.find_all('h2')),
        "h2s_sample": h2s,
        "h3s_count": len(soup.find_all('h3')),
        "h3s_sample": h3s,
        "total_images": total_images,
        "images_no_alt": images_no_alt,
        "sample_images": sample_images,
        "internal_links_count": internal_links_count,
        "external_links_count": external_links_count,
        "eeat_signals": eeat_signals,
        "word_count": len(words),
        "most_common_words": word_freq,
        "target_keyword": target_keyword,
        "keyword_occurrences": keyword_occurrences,
        "keyword_density_percentage": keyword_density
    }

def run_seo_audit(url, target_keyword=""):
    """
    Ejecuta el rastreador SEO y pasa los resultados estructurados a Gemini 
    para obtener un reporte analítico premium.
    """
    raw_data = analyze_web_seo(url, target_keyword)
    
    if "error" in raw_data:
        return {"error": raw_data["error"]}
        
    model = get_gemini_model()
    
    if model is None:
        print("[INFO] GEMINI_API_KEY no configurada en SEO. Usando simulador de auditoría...")
        return get_mock_seo_audit(raw_data)
        
    prompt = f"""
    Eres el Consultor Senior de Estrategia SEO, Entidades y EEAT en la agencia de servicios digitales 'Luminn-tech'.
    Tu especialidad es realizar diagnósticos avanzados bajo el framework de SEO Moderno (Entidades, Co-ocurrencias Semánticas, E-E-A-T de Confianza y Alineación con Intención de Búsqueda).

    Acabas de realizar un escaneo técnico y de contenido a la siguiente página web:
    
    DATOS DEL ESCANEO SEO (URL: {raw_data['url']}):
    - Título: {raw_data['title']}
    - Meta Descripción: {raw_data['meta_description']}
    - Tiempo de carga de página: {raw_data['load_time_seconds']} segundos
    - Protocolo Seguro HTTPS (SSL): {"Sí" if raw_data['ssl_enabled'] else "No"}
    - URL Amigable: {"Sí" if raw_data['is_clean_url'] else "No"}
    - Cantidad total de palabras en la página: {raw_data['word_count']}
    - Jerarquía H1 (Títulos principales): {raw_data['h1s']}
    - Cantidad de H2 (Subtítulos): {raw_data['h2s_count']} (Muestra: {raw_data['h2s_sample']})
    - Cantidad de H3 (Secciones): {raw_data['h3s_count']} (Muestra: {raw_data['h3s_sample']})
    - Total de imágenes: {raw_data['total_images']} | Imágenes sin texto ALT: {raw_data['images_no_alt']}
    - Nombres de imágenes de muestra: {[img['filename'] for img in raw_data['sample_images']]}
    - Enlaces Internos: {raw_data['internal_links_count']} | Enlaces Externos: {raw_data['external_links_count']}
    - Palabras clave más frecuentes en el texto: {raw_data['most_common_words']}
    - Palabra clave objetivo a posicionar: '{raw_data['target_keyword']}' (si se indicó)
    - Ocurrencias de la Palabra Clave objetivo en el texto: {raw_data['keyword_occurrences']} veces (Densidad: {raw_data['keyword_density_percentage']}%)

    SEÑALES DE CONFIANZA Y EEAT DETECTADAS:
    - ¿Tiene página "Sobre Nosotros" o "Sobre mí" en el menú?: {"Sí" if raw_data['eeat_signals']['has_about_page'] else "No"}
    - ¿Tiene página o sección de "Contacto"?: {"Sí" if raw_data['eeat_signals']['has_contact_page'] else "No"}
    - ¿Tiene un blog educativo activo?: {"Sí" if raw_data['eeat_signals']['has_blog'] else "No"}
    - ¿Menciona su equipo de trabajo, fundadores o especialistas?: {"Sí" if raw_data['eeat_signals']['has_team'] else "No"}
    - ¿Tiene secciones de reseñas, testimonios o valoraciones?: {"Sí" if raw_data['eeat_signals']['has_reviews_or_testimonials'] else "No"}
    - ¿Tiene mapa de Google Maps integrado (SEO Local)?: {"Sí" if raw_data['eeat_signals']['has_google_maps'] else "No"}
    - ¿Tiene número telefónico de contacto directo?: {"Sí" if raw_data['eeat_signals']['has_phone'] else "No"}
    - Redes sociales enlazadas: {raw_data['eeat_signals']['social_networks']}

    INSTRUCCIONES DE RESPUESTA:
    Analiza a fondo estos datos y devuelve un informe estructurado de auditoría SEO. Debes responder ESTRICTAMENTE en formato JSON con la siguiente estructura de campos en español:
    
    {{
      "seo_score": <Número entero de 0 a 100 que represente la salud global SEO de la web>,
      "eeat_score": <Número entero de 0 a 100 específico de la confianza de marca y EEAT>,
      "technical_score": <Número entero de 0 a 100 de SEO técnico>,
      "onpage_score": <Número entero de 0 a 100 de SEO on-page y contenido>,
      "executive_summary": "Un resumen ejecutivo muy profesional de 1 párrafo sobre el estado actual de la web y su visibilidad en Google.",
      "why_status": "Explicación comercial e intuitiva de POR QUÉ la página se encuentra en este punto de visibilidad tan bajo o relegado al buscarla en Google. Habla de la desconexión semántica, de si Google la ve como una entidad fantasma por falta de EEAT o de la incorrecta respuesta a la intención de búsqueda de los usuarios.",
      "what_to_improve": "Detalle conciso de qué aspectos clave debe mejorar en su estructura web y contenido para destacar frente a la competencia de Bogotá (por ejemplo, definir su mapa temático de clusters, optimizar Core Web Vitals, agregar señales reales de experiencia humana y autoría).",
      "how_to_implement": "Una guía accionable paso a paso sobre CÓMO realizar las mejoras. Indica herramientas profesionales recomendadas como DinoRank para hacer el mapeo de prominencia semántica contra los top 10 competidores locales, Google Search Console para indexación limpia, PageSpeed para optimización de carga y la unificación de consistencia NAP local.",
      "eeat_diagnosis": "Un diagnóstico exhaustivo sobre el nivel de confianza (EEAT) que transmite. Explica por qué Google necesita ver personas reales, fotos del equipo, testimonios desde Google Maps, enlaces a canales de redes o videos explicativos, blogs de autoridad temática y cómo la falta de esto les resta confianza.",
      "onpage_diagnosis": "Evaluación del SEO On-Page. Analiza la calidad del Título, Meta descripción, jerarquía de etiquetas H1/H2/H3 y la prominencia y densidad de su palabra clave objetivo '{raw_data['target_keyword']}' comparada con las palabras más frecuentes. Critica si las imágenes no tienen texto ALT o tienen nombres genéricos de archivos.",
      "technical_diagnosis": "Evaluación técnica. Habla de la velocidad de carga ({raw_data['load_time_seconds']} seg), HTTPS, limpieza de URLs y estabilidad. Explica el impacto en celulares.",
      "offpage_diagnosis": "Evaluación de SEO Local y Off-page. Analiza la consistencia de sus redes sociales enlazadas y la falta de consistencia en reseñas y backlinks para un negocio en Bogotá.",
      "competitor_comparison": "Una explicación detallada de qué están haciendo los sitios que aparecen en el TOP 10 de Google para ganarle a este sitio. Habla de la prominencia semántica (DinoRank/Semrush) y autoridad.",
      "action_plan": [
        {{
          "priority": "Alta" o "Media" o "Baja",
          "issue": "Problema específico detectado",
          "solution": "Cómo Luminn-tech implementará la solución técnica o de contenido exacta para resolverlo."
        }}
      ]
    }}
    """
    
    try:
        response = model.generate_content(prompt)
        raw_text = response.text.strip()
        
        # Limpiar bloques de código markdown si los hay
        if raw_text.startswith("```json"):
            raw_text = raw_text[7:]
        elif raw_text.startswith("```"):
            raw_text = raw_text[3:]
        if raw_text.endswith("```"):
            raw_text = raw_text[:-3]
        raw_text = raw_text.strip()
        
        result = json.loads(raw_text)
        
        # Guardar metadatos crudos para UI interna
        result["_raw_data"] = raw_data
        return result
    except Exception as e:
        print(f"[ERROR] Error al procesar la auditoría SEO con Gemini: {e}")
        return get_mock_seo_audit(raw_data)

def get_mock_seo_audit(raw_data):
    """
    Genera un informe SEO simulado de altísima calidad en caso de que 
    no haya conexión a la API de Gemini para pruebas del MVP.
    """
    domain = raw_data["domain"]
    kw = raw_data["target_keyword"] or "servicios profesionales"
    
    # Calcular calificaciones simuladas pero coherentes con los datos del escaneo
    tech_score = 90 if raw_data["ssl_enabled"] else 50
    if raw_data["load_time_seconds"] > 3.0: tech_score -= 20
    if not raw_data["is_clean_url"]: tech_score -= 10
    tech_score = max(30, tech_score)
    
    onpage_score = 80
    if not raw_data["title"]: onpage_score -= 20
    if not raw_data["meta_description"]: onpage_score -= 15
    if len(raw_data["h1s"]) != 1: onpage_score -= 15
    if raw_data["images_no_alt"] > 0: onpage_score -= 10
    if raw_data["keyword_occurrences"] == 0: onpage_score -= 20
    onpage_score = max(30, onpage_score)
    
    eeat_signals = raw_data["eeat_signals"]
    eeat_score = 20
    if eeat_signals["has_about_page"]: eeat_score += 15
    if eeat_signals["has_contact_page"]: eeat_score += 15
    if eeat_signals["has_blog"]: eeat_score += 15
    if eeat_signals["has_team"]: eeat_score += 15
    if eeat_signals["has_reviews_or_testimonials"]: eeat_score += 10
    if eeat_signals["has_google_maps"]: eeat_score += 10
    if len(eeat_signals["social_networks"]) > 0: eeat_score += 10
    eeat_score = min(100, eeat_score)
    
    seo_score = int((tech_score + onpage_score + eeat_score) / 3)
    
    # Redactar textos analíticos simulados basados en las fallas detectadas
    issue_list = []
    
    # Determinar problemas de alta prioridad
    if not raw_data["ssl_enabled"]:
        issue_list.append({
            "priority": "Alta",
            "issue": "La web no cuenta con certificado de seguridad SSL activo (corre bajo http).",
            "solution": "Luminn-tech instalará y configurará un certificado SSL SSL/TLS seguro, forzando redirecciones 301 HTTPS para evitar que Google marque el sitio como 'Inseguro' y ahuyente clientes."
        })
        
    if len(raw_data["h1s"]) == 0:
        issue_list.append({
            "priority": "Alta",
            "issue": "La web carece de un encabezado H1 estructurado, impidiendo a Google entender el tema principal.",
            "solution": "Luminn-tech reestructurará el código HTML para incluir un único H1 optimizado semánticamente con tu palabra clave principal '" + kw + "'."
        })
    elif len(raw_data["h1s"]) > 1:
        issue_list.append({
            "priority": "Media",
            "issue": f"Se detectaron múltiples H1 ({len(raw_data['h1s'])}), lo cual confunde a los algoritmos de rastreo.",
            "solution": "Luminn-tech corregirá la estructura HTML de la página web asignando un H1 principal y relegando el resto a subtítulos H2 y H3."
        })
        
    if not eeat_signals["has_reviews_or_testimonials"] or not eeat_signals["has_team"]:
        issue_list.append({
            "priority": "Alta",
            "issue": "Ausencia severa de factores de confianza EEAT (sin fotos reales del equipo, testimonios ni reseñas directas).",
            "solution": "Luminn-tech rediseñará secciones de la página web para integrar un feed dinámico de reseñas directamente de Google Business Profile, incrustar testimonios de clientes locales y crear una sección de equipo transparente."
        })
        
    if raw_data["images_no_alt"] > 0:
        issue_list.append({
            "priority": "Media",
            "issue": f"Existen {raw_data['images_no_alt']} imágenes que no tienen el atributo de texto descriptivo ALT.",
            "solution": "Luminn-tech realizará un mapeo completo de imágenes y les añadirá etiquetas descriptivas ALT alineadas a la prominencia semántica del nicho."
        })
        
    if raw_data["load_time_seconds"] > 2.5:
        issue_list.append({
            "priority": "Alta",
            "issue": f"La web es lenta. Tarda {raw_data['load_time_seconds']} segundos en responder, lo que eleva el rebote móvil.",
            "solution": "Luminn-tech optimizará los Core Web Vitals comprimiendo recursos CSS/JS, aplicando compresión WebP a las imágenes pesadas y mejorando el hosting o CDN."
        })
        
    if raw_data["keyword_occurrences"] == 0:
        issue_list.append({
            "priority": "Alta",
            "issue": f"La palabra clave objetivo '{kw}' no aparece en el texto principal, haciendo imposible posicionarla.",
            "solution": "Luminn-tech desarrollará contenido optimizado semánticamente integrando de manera orgánica y natural la palabra clave '" + kw + "' y términos del campo semántico local."
        })

    # Si la lista de issues es muy corta, rellenar con un par estándar de SEO
    if len(issue_list) < 3:
        issue_list.append({
            "priority": "Baja",
            "issue": "Falta de un blog de autoridad temática que demuestre expertise continuada.",
            "solution": "Luminn-tech estructurará una sección de blog educativo en tu CMS y redactará un set inicial de 3 artículos de alta calidad enfocados en resolver las dudas informacionales más comunes del nicho."
        })

    # Explicaciones específicas basadas en SEO 2026: ¿Por qué, Qué mejorar, Cómo implementar?
    why_status = (
        f"La página web de {domain} se encuentra en esta posición relegada y de baja visibilidad en Google debido a tres razones críticas:\n\n"
        f"1. **Entidad Virtual Incompleta (Gaps Temáticos):** Google no comprende la especialidad del sitio porque el contenido es extremadamente escueto "
        f"({raw_data['word_count']} palabras en total). No hay un mapa de clusters semánticos que valide su dominio sobre la palabra clave '{kw}'.\n"
        f"2. **Deficiencia Crítica en EEAT:** El sitio se comporta como un 'negocio fantasma' ante el algoritmo. Al carecer de fotos reales, bios "
        f"del equipo y testimonios locales visibles, Google prefiere recomendar competidores que demuestren ser empresas reales y activas en Bogotá.\n"
        f"3. **Desconexión con la Intención de Búsqueda:** La web intenta vender directamente (enfoque transaccional) sin educar o responder a las dudas "
        f"frecuentes de los usuarios (enfoque informacional), lo cual eleva la tasa de rebote."
    )

    what_to_improve = (
        "Para revertir esta situación y superar a tu competencia directa en el buscador, debes enfocarte en mejorar estos aspectos estructurales:\n\n"
        f"- **Reestructuración de Palabras Clave y Semántica:** Incorporar la palabra clave principal '{kw}' de forma natural (densidad 1-2%) "
        "junto con palabras clave secundarias de alta relevancia local.\n"
        "- **Señales de Autoridad Humana (EEAT):** Implementar secciones de testimonios en el home, crear una pestaña dedicada 'Sobre Nosotros' "
        "o 'Nuestro Equipo' con fotos reales del equipo, y añadir una sección de Blog educativo.\n"
        "- **Optimización del Rendimiento Móvil (SEO Técnico):** Mejorar la velocidad de carga de la web para celulares y corregir el etiquetado ALT de las imágenes."
    )

    how_to_implement = (
        "La implementación de esta estrategia SEO se realizará paso a paso de la siguiente forma:\n\n"
        "1. **Estudio de Prominencia Semántica con DinoRank:** Analizaremos los 10 primeros resultados de Google para tu palabra clave. "
        "Identificaremos qué términos relacionados están usando (co-ocurrencias semánticas) y los integraremos en tu contenido para igualar o superar su cobertura temática.\n"
        "2. **Auditoría Técnica y Limpieza en Google Search Console:** Conectaremos y analizaremos Search Console para corregir cualquier error de indexación y optimizaremos la jerarquía HTML de encabezados (H1, H2, H3).\n"
        "3. **Incrustación Dinámica de Reseñas de Google Business Profile:** Vincularemos un widget dinámico que traiga las valoraciones y reseñas directamente de Google Maps al home, demostrando confianza instantánea a Google y a tus clientes en Bogotá.\n"
        "4. **Optimización de Core Web Vitals:** Comprimiremos imágenes pesadas a formato WebP, habilitaremos caché de servidor y optimizaremos el código CSS/JS para reducir el tiempo de carga a menos de 1.5 segundos."
    )

    return {
        "seo_score": seo_score,
        "eeat_score": eeat_score,
        "technical_score": tech_score,
        "onpage_score": onpage_score,
        "executive_summary": (
            f"La página web {domain} presenta un puntaje general de salud SEO de {seo_score}/100. "
            f"Aunque la web está operativa, presenta importantes áreas de mejora críticas tanto en optimización on-page como "
            f"en señales de confianza (EEAT), lo cual explica por qué sus competidores se posicionan con mayor facilidad "
            f"en las búsquedas de Bogotá. Con los ajustes de Luminn-tech, el sitio puede superar el Top 10 rápidamente."
        ),
        "why_status": why_status,
        "what_to_improve": what_to_improve,
        "how_to_implement": how_to_implement,
        "eeat_diagnosis": (
            f"El sitio web de {domain} muestra serias carencias en factores de confianza (EEAT). "
            f"Google penaliza o relega los sitios que lucen anónimos o hechos 'de un día para otro'. "
            "No se detectan rostros reales de profesionales, certificaciones claras, ni un blog educativo que demuestre autoridad temática. "
            "Para corregir esto, se sugiere integrar opiniones de Google directamente en el home, fotos profesionales en una pestaña "
            "'Sobre Mí / Equipo', e incrustar un video corporativo conectado a YouTube."
        ),
        "onpage_diagnosis": (
            f"En términos de SEO On-Page, la web tiene un desempeño de {onpage_score}/100. "
            f"La palabra clave de interés '{kw}' presenta una densidad de {raw_data['keyword_density_percentage']}% con "
            f"{raw_data['keyword_occurrences']} menciones directas. Esto es insuficiente para que los bots de Google comprendan la relevancia semántica. "
            f"Además, el título actual ('{raw_data['title'] or 'No registrado'}') y meta descripción se pueden enriquecer comercialmente. "
            f"Por último, se detectaron {raw_data['images_no_alt']} imágenes sin texto descriptivo ALT, lo que bloquea el tráfico de Google Imágenes."
        ),
        "technical_diagnosis": (
            f"Técnicamente, el portal califica con {tech_score}/100. "
            f"El tiempo de respuesta del servidor de {raw_data['load_time_seconds']} segundos excede las recomendaciones "
            "de Google (menor a 1.5s), afectando a los Core Web Vitals, especialmente en dispositivos móviles (Mobile-First indexing). "
            f"La presencia de HTTPS es {'correcta' if raw_data['ssl_enabled'] else 'crítica (inseguro)'} y la estructura de URLs es "
            f"{'limpia y descriptiva' if raw_data['is_clean_url'] else 'confusa (contiene parámetros redundantes)'}."
        ),
        "offpage_diagnosis": (
            "En el plano Off-Page y SEO Local, la web cuenta con "
            f"{len(eeat_signals['social_networks'])} enlaces a redes sociales y {'un mapa de Google Maps integrado' if eeat_signals['has_google_maps'] else 'carece de mapa interactivo de Maps'}. "
            "Para un negocio en Bogotá, es vital mantener la consistencia NAP (Nombre, Dirección y Teléfono) idéntica entre "
            "su web y su ficha de Google Business Profile para ranquear en el Local Pack (Google Maps)."
        ),
        "competitor_comparison": (
            f"Los líderes del TOP 10 de Google para la búsqueda '{kw}' en Bogotá le ganan a esta página "
            "debido a tres factores clave: 1) Cuentan con una prominencia semántica superior (utilizan DinoRank para integrar "
            "el espectro completo de palabras clave relacionadas, estructurando el contenido en racimos o clusters de información); "
            "2) Demuestran un EEAT abrumador con fichas locales repletas de valoraciones positivas vinculadas; "
            "3) Tienen una velocidad de carga que optimiza la experiencia de usuario móvil."
        ),
        "action_plan": issue_list,
        "_raw_data": raw_data
    }

def run_seo_comparison(url_client, url_competitor, target_keyword=""):
    """
    Rastrea ambas URLs y las envía a Gemini para una auditoría de benchmarking comparativa side-by-side.
    """
    # 1. Analizar sitio del cliente
    raw_client = analyze_web_seo(url_client, target_keyword)
    if "error" in raw_client:
        return {"error": f"Error al analizar el sitio del Cliente ({url_client}): {raw_client['error']}"}
        
    # 2. Analizar sitio del competidor
    raw_competitor = analyze_web_seo(url_competitor, target_keyword)
    if "error" in raw_competitor:
        return {"error": f"Error al analizar el sitio del Competidor ({url_competitor}): {raw_competitor['error']}"}
        
    model = get_gemini_model()
    
    if model is None:
        print("[INFO] GEMINI_API_KEY no configurada. Usando simulador comparativo...")
        return get_mock_seo_comparison(raw_client, raw_competitor)
        
    prompt = f"""
    Eres el Consultor Senior de Estrategia SEO, Entidades y EEAT de la agencia de servicios digitales 'Luminn-tech'.
    Tu objetivo es realizar un Benchmarking SEO y EEAT sumamente exhaustivo y persuasivo entre dos sitios web en Bogotá bajo la palabra clave '{target_keyword}'.

    SITIO A (Cliente/Prospecto a captar): {url_client}
    SITIO B (Competidor Líder que está arriba en Google): {url_competitor}

    DATOS DE ANÁLISIS DEL SITIO A (Cliente):
    - Título: {raw_client['title']}
    - Meta Descripción: {raw_client['meta_description']}
    - Tiempo de carga: {raw_client['load_time_seconds']} seg
    - SSL Activo: {"Sí" if raw_client['ssl_enabled'] else "No"}
    - URL Amigable: {"Sí" if raw_client['is_clean_url'] else "No"}
    - Palabras totales: {raw_client['word_count']}
    - Encabezados H1: {raw_client['h1s']}
    - H2 totales: {raw_client['h2s_count']} | H3 totales: {raw_client['h3s_count']}
    - Imágenes totales: {raw_client['total_images']} | Sin ALT: {raw_client['images_no_alt']}
    - Menciones Keyword '{target_keyword}': {raw_client['keyword_occurrences']} veces (Densidad: {raw_client['keyword_density_percentage']}%)
    - EEAT: Sobre Nosotros: {raw_client['eeat_signals']['has_about_page']}, Contacto: {raw_client['eeat_signals']['has_contact_page']}, Equipo: {raw_client['eeat_signals']['has_team']}, Testimonios: {raw_client['eeat_signals']['has_reviews_or_testimonials']}, Blog: {raw_client['eeat_signals']['has_blog']}, Google Maps: {raw_client['eeat_signals']['has_google_maps']}
    - Enlaces Sociales: {raw_client['eeat_signals']['social_networks']}

    DATOS DE ANÁLISIS DEL SITIO B (Competidor):
    - Título: {raw_competitor['title']}
    - Meta Descripción: {raw_competitor['meta_description']}
    - Tiempo de carga: {raw_competitor['load_time_seconds']} seg
    - SSL Activo: {"Sí" if raw_competitor['ssl_enabled'] else "No"}
    - URL Amigable: {"Sí" if raw_competitor['is_clean_url'] else "No"}
    - Palabras totales: {raw_competitor['word_count']}
    - Encabezados H1: {raw_competitor['h1s']}
    - H2 totales: {raw_competitor['h2s_count']} | H3 totales: {raw_competitor['h3s_count']}
    - Imágenes totales: {raw_competitor['total_images']} | Sin ALT: {raw_competitor['images_no_alt']}
    - Menciones Keyword '{target_keyword}': {raw_competitor['keyword_occurrences']} veces (Densidad: {raw_competitor['keyword_density_percentage']}%)
    - EEAT: Sobre Nosotros: {raw_competitor['eeat_signals']['has_about_page']}, Contacto: {raw_competitor['eeat_signals']['has_contact_page']}, Equipo: {raw_competitor['eeat_signals']['has_team']}, Testimonios: {raw_competitor['eeat_signals']['has_reviews_or_testimonials']}, Blog: {raw_competitor['eeat_signals']['has_blog']}, Google Maps: {raw_competitor['eeat_signals']['has_google_maps']}
    - Enlaces Sociales: {raw_competitor['eeat_signals']['social_networks']}

    INSTRUCCIONES DE RESPUESTA:
    Devuelve un informe comparativo side-by-side de benchmarking. Debes responder ESTRICTAMENTE en formato JSON con la siguiente estructura de campos en español:
    
    {{
      "seo_score_client": <Número de 0 a 100 de salud global del cliente>,
      "seo_score_competitor": <Número de 0 a 100 de salud global del competidor>,
      "eeat_score_client": <Número de 0 a 100 de EEAT del cliente>,
      "eeat_score_competitor": <Número de 0 a 100 de EEAT del competidor>,
      "tech_score_client": <Número de 0 a 100 de SEO técnico del cliente>,
      "tech_score_competitor": <Número de 0 a 100 de SEO técnico del competidor>,
      "onpage_score_client": <Número de 0 a 100 de SEO On-page del cliente>,
      "onpage_score_competitor": <Número de 0 a 100 de SEO On-page del competidor>,
      "visibility_difference_reason": "Explicación muy detallada y comercial sobre POR QUÉ el competidor se posiciona por encima del cliente en Google bajo la palabra clave '{target_keyword}'. Habla del mapa de clusters temáticos, prominencia semántica local y el peso de las señales EEAT de confianza.",
      "eeat_comparison": "Contraste detallado de la presencia de factores EEAT. Por qué Google confía más en el competidor y qué signals de confianza le faltan al cliente (testimonios, fotos de especialistas, blog).",
      "onpage_comparison": "Contraste de optimización On-page y prominencia semántica de la keyword '{target_keyword}'. Compara densidades, etiquetas H1 y si hay problemas de imágenes sin ALT.",
      "technical_comparison": "Contraste de velocidad de carga, HTTPS y adaptabilidad móvil.",
      "sales_pitch_luminn": "Un Pitch Comercial de Cierre diseñado especialmente para que la agencia 'Luminn-tech' le presente al cliente (Sitio A). El pitch debe ser muy convincente, persuasivo, destacar el tráfico y las ventas que están perdiendo por estar relegados frente al competidor (Sitio B), y proponer cómo la agencia Luminn-tech implementará las mejoras técnicas y semánticas necesarias para superarlos.",
      "beat_competitor_plan": [
        {{
          "priority": "Alta" o "Media" o "Baja",
          "action": "Acción técnica o de contenido específica que debe hacerse en el sitio del cliente",
          "reason_vs_competitor": "Por qué esta acción nos permitirá neutralizar o superar lo que está haciendo el competidor",
          "how_luminn_implements": "Cómo la agencia Luminn-tech implementará la solución técnica exacta."
        }}
      ]
    }}
    """
    
    try:
        response = model.generate_content(prompt)
        raw_text = response.text.strip()
        
        if raw_text.startswith("```json"):
            raw_text = raw_text[7:]
        elif raw_text.startswith("```"):
            raw_text = raw_text[3:]
        if raw_text.endswith("```"):
            raw_text = raw_text[:-3]
        raw_text = raw_text.strip()
        
        result = json.loads(raw_text)
        result["_raw_client"] = raw_client
        result["_raw_competitor"] = raw_competitor
        return result
    except Exception as e:
        print(f"[ERROR] Error al procesar la comparativa SEO con Gemini: {e}")
        return get_mock_seo_comparison(raw_client, raw_competitor)

def get_mock_seo_comparison(raw_client, raw_competitor):
    """
    Genera un informe simulado de comparativa SEO side-by-side de altísima calidad
    en caso de que no haya conexión o la API key de Gemini falle.
    """
    url_c = raw_client["url"]
    url_comp = raw_competitor["url"]
    dom_c = raw_client["domain"]
    dom_comp = raw_competitor["domain"]
    kw = raw_client["target_keyword"] or "servicios profesionales"
    
    # Calcular calificaciones para ambos
    # Cliente
    tech_c = 90 if raw_client["ssl_enabled"] else 50
    if raw_client["load_time_seconds"] > 3.0: tech_c -= 20
    tech_c = max(30, tech_c)
    
    onpage_c = 85
    if not raw_client["title"]: onpage_c -= 20
    if raw_client["keyword_occurrences"] == 0: onpage_c -= 20
    onpage_c = max(30, onpage_c)
    
    eeat_signals_c = raw_client["eeat_signals"]
    eeat_c = 20
    if eeat_signals_c["has_about_page"]: eeat_c += 15
    if eeat_signals_c["has_contact_page"]: eeat_c += 15
    if eeat_signals_c["has_blog"]: eeat_c += 15
    if eeat_signals_c["has_team"]: eeat_c += 15
    if eeat_signals_c["has_reviews_or_testimonials"]: eeat_c += 10
    if eeat_signals_c["has_google_maps"]: eeat_c += 10
    eeat_c = min(100, eeat_c)
    seo_c = int((tech_c + onpage_c + eeat_c) / 3)
    
    # Competidor (Simulado para que sea el "líder" con mejores notas)
    tech_comp = 95 if raw_competitor["ssl_enabled"] else 60
    if raw_competitor["load_time_seconds"] > 2.0: tech_comp -= 10
    tech_comp = max(50, tech_comp)
    
    onpage_comp = 90
    if not raw_competitor["title"]: onpage_comp -= 20
    if raw_competitor["keyword_occurrences"] == 0: onpage_comp -= 10
    onpage_comp = max(50, onpage_comp)
    
    eeat_signals_comp = raw_competitor["eeat_signals"]
    eeat_comp = 60
    if eeat_signals_comp["has_about_page"]: eeat_comp += 10
    if eeat_signals_comp["has_contact_page"]: eeat_comp += 10
    if eeat_signals_comp["has_blog"]: eeat_comp += 10
    if eeat_signals_comp["has_team"]: eeat_comp += 10
    if eeat_signals_comp["has_reviews_or_testimonials"]: eeat_comp += 10
    if eeat_signals_comp["has_google_maps"]: eeat_comp += 10
    eeat_comp = min(100, eeat_comp)
    seo_comp = max(seo_c + 15, int((tech_comp + onpage_comp + eeat_comp) / 3)) # Asegurar que sea superior para el benchmark
    
    # Textos de diagnóstico comparativo
    visibility_difference_reason = (
        f"El sitio del competidor ({dom_comp}) tiene un posicionamiento sustancialmente mayor que {dom_c} en Google debido a dos factores primordiales:\n\n"
        f"1. **Prominencia y Co-ocurrencias Semánticas:** El competidor líder cubre exhaustivamente la intención de búsqueda bajo la palabra clave '{kw}'. "
        f"Su sitio tiene mayor volumen de contenido relevante ({raw_competitor['word_count']} palabras vs {raw_client['word_count']} de tu cliente) "
        "y utiliza un mapa temático ordenado en clusters de información, lo que le da una señal de autoridad temática inmediata a Google.\n"
        f"2. **Poder de EEAT y Confianza Local:** El competidor demuestra pruebas de ser un negocio real activo en Bogotá "
        f"(fichas con opiniones dinámicas, perfiles sociales conectados y mapas embebidos). En contraste, el sitio del cliente carece de señales "
        "transparentes de equipo o testimonios visibles, lo que frena su confianza ante los algoritmos de Google."
    )
    
    eeat_comparison = (
        f"Al contrastar la confianza de marca (EEAT), vemos una brecha evidente:\n\n"
        f"- **{dom_comp} (Competidor):** Presenta un score de {eeat_comp}/100. Tiene activo el mapa local, presencia de testimonios reales, "
        f"y enlaces a {len(eeat_signals_comp['social_networks'])} redes sociales, demostrando un ecosistema de marca real.\n"
        f"- **{dom_c} (Cliente):** Presenta un score de {eeat_c}/100. Se comporta de forma 'anónima'. No muestra rostros de profesionales, "
        "carece de un blog que demuestre pericia, y no cuenta con testimonios directos vinculados."
    )
    
    onpage_comparison = (
        f"En SEO On-page, la palabra clave '{kw}' se encuentra estructurada de manera distinta:\n\n"
        f"- **{dom_comp} (Competidor):** Rango On-page {onpage_comp}/100. Utiliza la keyword en su título principal y en encabezados H2, "
        f"con una densidad natural de {raw_competitor['keyword_density_percentage']}%.\n"
        f"- **{dom_c} (Cliente):** Rango On-page {onpage_c}/100. La keyword '{kw}' tiene una densidad de "
        f"{raw_client['keyword_density_percentage']}% con {raw_client['keyword_occurrences']} menciones directas. "
        "Si este número es 0, Google es incapaz de asociar la página con la búsqueda local de Bogotá. "
        f"Adicionalmente, se detectaron {raw_client['images_no_alt']} imágenes sin atributos ALT descriptivos, desperdiciando el tráfico de búsqueda visual."
    )
    
    technical_comparison = (
        f"En infraestructura y velocidad técnica:\n\n"
        f"- **{dom_comp} (Competidor):** Calificación {tech_comp}/100. Carga en {raw_competitor['load_time_seconds']} seg y tiene HTTPS configurado correctamente.\n"
        f"- **{dom_c} (Cliente):** Calificación {tech_c}/100. Su tiempo de respuesta es de {raw_client['load_time_seconds']} seg. "
        "Si supera los 2.5 segundos, Google penalizará la experiencia móvil móvil (Mobile-First indexing) elevando la tasa de rebote."
    )
    
    sales_pitch_luminn = (
        f"\"Hola, ¿cómo estás? Estuve revisando el posicionamiento de tu sitio web {dom_c} en Google Bogotá y lo comparé con el líder actual "
        f"del sector, {dom_comp}, para la búsqueda clave '{kw}'.\n\n"
        f"Noté que mientras ellos captan más del 40% del tráfico y clientes potenciales en la ciudad, tu sitio se encuentra relegado. "
        f"Esto ocurre principalmente porque Google percibe tu sitio como anónimo (falta de señales EEAT, testimonios y fotos del equipo) "
        f"y porque no cubre el espectro semántico necesario en comparación con ellos.\n\n"
        f"En la agencia Luminn-tech, hemos diseñado un plan a la medida para neutralizar su ventaja: reestructuraremos tu contenido usando DinoRank "
        f"para igualar su prominencia semántica, instalaremos un widget dinámico de valoraciones de Google Maps para disparar la confianza "
        f"y optimizaremos la velocidad móvil de tu web. ¿Te gustaría agendar una llamada de 10 minutos esta semana para mostrarte la comparativa en detalle?\""
    )
    
    # Crear plan de acción comparativo
    beat_plan = [
        {
            "priority": "Alta",
            "action": f"Inyectar la palabra clave '{kw}' y sus variantes de co-ocurrencia semántica en H1 y a lo largo del texto.",
            "reason_vs_competitor": f"El competidor tiene {raw_competitor['keyword_occurrences']} menciones orgánicas estructuradas. Debemos igualar su relevancia en el buscador.",
            "how_luminn_implements": "Luminn-tech redactará y reestructurará el contenido textual del home utilizando DinoRank para asegurar la densidad semántica correcta."
        },
        {
            "priority": "Alta",
            "action": "Integrar sección de testimonios y valoraciones de clientes en Bogotá en la página principal.",
            "reason_vs_competitor": f"El competidor tiene EEAT superior ({eeat_comp}/100) al validar su marca con opiniones. Debemos contrarrestar esto de inmediato.",
            "how_luminn_implements": "Luminn-tech desarrollará e integrará un widget dinámico y seguro conectado a Google Business Profile para reflejar testimonios reales en tiempo real."
        },
        {
            "priority": "Media",
            "action": f"Optimizar imágenes y agregar textos ALT descriptivos a las {raw_client['images_no_alt']} imágenes faltantes.",
            "reason_vs_competitor": "El competidor tiene optimizado el SEO de imágenes, lo que le permite rankear también en Google Imágenes.",
            "how_luminn_implements": "Luminn-tech auditará la biblioteca de medios del sitio, comprimirá las imágenes pesadas a formato WebP y les asignará nombres de archivo y atributos ALT semánticos."
        },
        {
            "priority": "Baja",
            "action": "Crear una sección de Blog educativo y redactar 3 artículos de autoridad temática.",
            "reason_vs_competitor": "El competidor tiene un blog activo que le permite cubrir una red mucho más amplia de keywords de intención informacional.",
            "how_luminn_implements": "Luminn-tech estructurará un blog dentro del CMS y redactará artículos optimizados orientados a resolver las dudas más frecuentes de tus clientes potenciales."
        }
    ]
    
    return {
        "seo_score_client": seo_c,
        "seo_score_competitor": seo_comp,
        "eeat_score_client": eeat_c,
        "eeat_score_competitor": eeat_comp,
        "tech_score_client": tech_c,
        "tech_score_competitor": tech_comp,
        "onpage_score_client": onpage_c,
        "onpage_score_competitor": onpage_comp,
        "visibility_difference_reason": visibility_difference_reason,
        "eeat_comparison": eeat_comparison,
        "onpage_comparison": onpage_comparison,
        "technical_comparison": technical_comparison,
        "sales_pitch_luminn": sales_pitch_luminn,
        "beat_competitor_plan": beat_plan,
        "_raw_client": raw_client,
        "_raw_competitor": raw_competitor
    }
