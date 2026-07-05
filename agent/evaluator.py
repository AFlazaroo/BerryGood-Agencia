import os
import json
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

def get_gemini_model():
    """Inicializa y retorna el modelo de Gemini si la API key es válida, de lo contrario None."""
    if not API_KEY or API_KEY.startswith("tu_api_key"):
        return None
    try:
        import google.generativeai as genai
        genai.configure(api_key=API_KEY)
        # Usamos gemini-1.5-flash que es rápido, económico y excelente para estructuración
        return genai.GenerativeModel(
            'gemini-2.5-flash',
            generation_config={"response_mime_type": "application/json"}
        )
    except Exception as e:
        print(f"[WARNING] Error al inicializar Gemini SDK: {e}")
        return None

def evaluate_prospect(business, web_analysis):
    """
    Evalúa a la empresa combinando datos de Google Maps y su sitio web.
    Determina el servicio recomendado de Luminn-tech, justificación y gancho comercial.
    """
    model = get_gemini_model()
    
    if model is None:
        print("[INFO] GEMINI_API_KEY no configurada. Usando simulador de IA...")
        return get_mock_evaluation(business, web_analysis)
        
    prompt = f"""
    Eres el Director Comercial Inteligente de 'Luminn-tech', una agencia de servicios digitales en Colombia que ofrece:
    1. 'Desarrollo Web' (Páginas premium, ecommerce, landing pages profesionales)
    2. 'SEO y posicionamiento' (Aparecer de primero en Google, SEO local, optimización de velocidad)
    3. 'Marketing digital' (Campañas de publicidad en Facebook/Google, gestión de reputación para negocios con calificaciones bajas en Maps)
    4. 'Automatización de procesos' (Chatbots de WhatsApp para agendar citas, automatización de facturación, CRM, automatización de tareas comerciales y administrativas)

    Tu mercado objetivo son PYMEs en Bogotá. Debes evaluar comercialmente al siguiente prospecto y determinar cuál de tus 4 servicios le beneficiaría más.

    DATOS DE LA EMPRESA (Desde Google Maps):
    - Nombre: {business['name']}
    - Dirección: {business['address']}
    - Teléfono: {business['phone']}
    - Rating de Google Maps: {business['rating']} de 5 estrellas (basado en {business['user_ratings_total']} opiniones)
    - Nicho/Giro: {business['niche']}

    DATOS DE AUDITORÍA WEB:
    - ¿Tiene página web?: {"Sí" if web_analysis['has_website'] else "No"}
    - Estado de la web: {web_analysis['status']}
    - Tecnologías detectadas: {", ".join(web_analysis['tech_detected']) if web_analysis['tech_detected'] else "Ninguna detectada o básica"}
    - Título del sitio: {web_analysis['title']}
    - Metadescripción: {web_analysis['description']}
    - Resumen del sitio web: {web_analysis['summary']}

    REGLAS DE EVALUACIÓN:
    1. Si NO tiene sitio web, o tiene un error grave (ej. Wix gratis, Blogspot, o caído) -> El servicio prioritario DEBE ser 'Desarrollo Web'.
    2. Si tiene sitio web pero su rating en Google es bajo (menor a 4.2) o tiene muy pocas opiniones (< 15) -> El servicio recomendado puede ser 'Marketing digital' enfocado en reputación y captación.
    3. Si tiene sitio web pero su título o descripción SEO son muy genéricos, o la web se reporta como Lenta -> El servicio prioritario es 'SEO y posicionamiento'.
    4. Si el negocio es del sector servicios que requiere agendamiento (ej: odontología, consultorios, restaurantes, talleres, servicios estéticos) y no se ve un software de reservas robusto en su resumen web -> Propón 'Automatización de procesos' (específicamente un Bot de WhatsApp para reservas automáticas).

    Responde ESTRICTAMENTE en formato JSON con la siguiente estructura de tres campos en español:
    {{
      "recommended_service": "Desarrollo Web" o "SEO y posicionamiento" o "Marketing digital" o "Automatización de procesos",
      "ai_analysis": "Un párrafo analizando en tono profesional y comercial los puntos débiles del negocio y cómo Luminn-tech puede solucionarlo.",
      "sales_pitch": "Un mensaje corto, persuasivo y personalizado de 3-4 líneas listo para enviarle por WhatsApp o correo. Debe saludar mencionando su negocio, resaltar una debilidad amigablemente y ofrecer una sesión de asesoría gratuita de Luminn-tech para solucionarlo."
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
        return result
    except Exception as e:
        print(f"[ERROR] Error al procesar la evaluación con Gemini: {e}")
        return get_mock_evaluation(business, web_analysis)

def get_mock_evaluation(business, web_analysis):
    """
    Genera una evaluación comercial simulada de alta calidad
    basada en reglas lógicas para el MVP sin API Keys.
    """
    name = business['name']
    niche = business['niche'].lower()
    
    # 1. Caso: Sin sitio web
    if not web_analysis['has_website']:
        service = "Desarrollo Web"
        analysis = (
            f"El negocio '{name}' no cuenta con presencia web oficial registrada en Google Maps. "
            "Hoy en día, las PYMEs en Bogotá pierden hasta un 50% de clientes potenciales frente a competidores que sí "
            "tienen presencia digital estructurada. Luminn-tech puede diseñar un sitio web profesional optimizado "
            "para dispositivos móviles que convierta visitas en ventas reales."
        )
        pitch = (
            f"Hola, equipo de {name}. 🌟 Notamos que cuentan con excelentes referencias en Google Maps, pero no encontramos "
            "su sitio web oficial. En Luminn-tech ayudamos a PYMEs en Bogotá a diseñar páginas web profesionales para que "
            "sus clientes los agenden directamente y se vean más profesionales. ¿Les interesaría una asesoría gratuita de 15 minutos "
            "esta semana para mostrarles cómo les ayudaría a captar más clientes?"
        )
        
    # 2. Caso: Wix gratis o blogspot
    elif "Wix" in web_analysis['tech_detected'] or "Blogspot" in web_analysis['tech_detected'] or "blogspot" in business.get('website', ''):
        service = "Desarrollo Web"
        analysis = (
            f"El negocio '{name}' utiliza una plataforma gratuita o de baja gama para su sitio web. Esto afecta "
            "la reputación digital y limita la capacidad de posicionamiento SEO local en Bogotá. Luminn-tech puede "
            "migrar este sitio a una plataforma premium y autoadministrable, dotando a la marca de un aspecto profesional."
        )
        pitch = (
            f"Hola, equipo de {name}. 👋 Estuvimos revisando su sitio web y nos encanta lo que hacen. Sin embargo, "
            "notamos que está construido en una plataforma gratuita que limita su velocidad y su posicionamiento en Google Bogotá. "
            "En Luminn-tech desarrollamos sitios web a la medida de alto rendimiento. ¿Les gustaría agendar una breve llamada "
            "para mostrarles cómo un sitio propio puede disparar sus ventas?"
        )
        
    # 3. Caso: Sector servicio y agendamiento (Automatización)
    elif any(x in niche for x in ["odont", "dent", "clinic", "consultor", "estet", "peluqu", "veterin"]):
        service = "Automatización de procesos"
        analysis = (
            f"Siendo '{name}' un negocio de servicios médicos/estéticos en Bogotá, la experiencia de reserva es clave. "
            "Tener que agendar citas manualmente por teléfono o chats informales genera cuellos de botella administrativos. "
            "Luminn-tech puede automatizar todo su flujo comercial integrando un Agente Virtual en WhatsApp "
            "que consulte disponibilidad, agende al cliente en tiempo real en su calendario y envíe recordatorios."
        )
        pitch = (
            f"Hola, ¿cómo están en {name}? 🩺 Vimos su excelente reputación en Bogotá. Para optimizar su tiempo, "
            "en Luminn-tech implementamos asistentes virtuales con IA para WhatsApp que agendan citas de pacientes en segundos, "
            "24/7 y sin intervención humana. Nos encantaría obsequiarles una demo en vivo de cómo funcionaría para su clínica. "
            "¿Les queda bien conversar unos minutos mañana?"
        )
        
    # 4. Caso: Reputación baja (Marketing)
    elif business['rating'] and business['rating'] < 4.2:
        service = "Marketing digital"
        analysis = (
            f"'{name}' tiene una calificación promedio de {business['rating']} estrellas en Google Maps. "
            "En Bogotá, los usuarios consultan mucho las calificaciones antes de elegir un comercio local. "
            "Luminn-tech puede diseñar una campaña de marketing de reputación, además de pauta digital localizada, "
            "para atraer más clientes y subir el rating mediante encuestas y flujos de satisfacción automatizados."
        )
        pitch = (
            f"Hola, equipo de {name}. 🚀 Vimos que tienen una gran oferta de servicios en Bogotá. Queremos ayudarles "
            "a destacar aún más frente a su competencia. En Luminn-tech nos especializamos en marketing digital y "
            "reputación online para ayudar a negocios locales a atraer más clientes y mejorar su visibilidad en Google Maps. "
            "¿Qué tal si conversamos esta semana para contarles nuestra estrategia?"
        )
        
    # 5. Caso por defecto (SEO)
    else:
        service = "SEO y posicionamiento"
        analysis = (
            f"'{name}' cuenta con una web activa pero su posicionamiento orgánico en el nicho de '{business['niche']}' "
            "en Bogotá tiene amplio margen de mejora. Se recomienda una estrategia de SEO local para optimizar las meta etiquetas, "
            "la ficha de Google Maps y las palabras clave de la web para aparecer en los primeros resultados."
        )
        pitch = (
            f"Hola, equipo de {name}. 💻 Analizamos su sitio web y vemos que hacen un gran trabajo en Bogotá, pero "
            "aún no están apareciendo en la primera página de búsquedas locales para su sector. En Luminn-tech ayudamos a PYMEs "
            "a posicionarse orgánicamente en Google para recibir llamadas y cotizaciones todos los días. ¿Conversamos 10 minutos "
            "sobre cómo superar a sus competidores?"
        )
        
    return {
        "recommended_service": service,
        "ai_analysis": analysis,
        "sales_pitch": pitch
    }
