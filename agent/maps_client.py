import os
import googlemaps
from dotenv import load_dotenv

load_dotenv()

# Cargar la API Key
API_KEY = os.getenv("GOOGLE_MAPS_API_KEY")

def get_maps_client():
    """Retorna el cliente de Google Maps si la API key es válida, de lo contrario None."""
    if not API_KEY or API_KEY.startswith("tu_api_key"):
        return None
    try:
        return googlemaps.Client(key=API_KEY)
    except Exception:
        return None

def search_businesses(niche, city="Bogota, Colombia", limit=10):
    """
    Busca empresas de un nicho específico en una ciudad.
    Retorna una lista de diccionarios con información detallada de cada negocio.
    """
    gmaps = get_maps_client()
    
    # Si no hay API Key configurada, usamos datos simulados de empresas reales en Bogotá
    if gmaps is None:
        print("[INFO] GOOGLE_MAPS_API_KEY no configurada. Usando datos de prueba (Simulación)...")
        return get_mock_businesses(niche)
        
    query = f"{niche} en {city}"
    try:
        # 1. Realizar búsqueda de texto
        places_result = gmaps.places(query=query)
        results = places_result.get("results", [])[:limit]
        
        businesses = []
        for place in results:
            place_id = place.get("place_id")
            
            # 2. Obtener detalles extendidos (teléfono, sitio web)
            details = gmaps.place(
                place_id=place_id,
                fields=["name", "formatted_address", "formatted_phone_number", "website", "rating", "user_ratings_total"]
            ).get("result", {})
            
            businesses.append({
                "place_id": place_id,
                "name": details.get("name"),
                "address": details.get("formatted_address"),
                "phone": details.get("formatted_phone_number"),
                "website": details.get("website"),
                "rating": details.get("rating"),
                "user_ratings_total": details.get("user_ratings_total", 0),
                "niche": niche
            })
            
        return businesses
    except Exception as e:
        print(f"[ERROR] Error al consultar la API de Google Maps: {e}")
        return get_mock_businesses(niche)

def get_mock_businesses(niche):
    """
    Retorna datos simulados realistas de empresas en Bogotá 
    según el nicho para pruebas inmediatas del MVP.
    """
    niche_lower = niche.lower()
    
    # Odontología / Salud
    if "odont" in niche_lower or "dent" in niche_lower or "clinic" in niche_lower:
        return [
            {
                "place_id": "mock_dental_1",
                "name": "Clínica Dental Sonrisas Bogotá",
                "address": "Cl. 122 #15-46, Usaquén, Bogotá",
                "phone": "+57 312 456 7890",
                "website": None,  # Sin sitio web -> Prospecto web/automatización
                "rating": 4.2,
                "user_ratings_total": 15,
                "niche": niche
            },
            {
                "place_id": "mock_dental_2",
                "name": "Odontología Estética del Norte",
                "address": "Av. Procl. #100-23, Suba, Bogotá",
                "phone": "+57 601 756 4321",
                "website": "http://odontologiaesteticadelnortebogota.blogspot.com",  # Blogspot viejo -> Prospecto rediseño/SEO
                "rating": 3.5,  # Rating bajo -> Prospecto marketing
                "user_ratings_total": 8,
                "niche": niche
            },
            {
                "place_id": "mock_dental_3",
                "name": "Dentisalud Unicentro",
                "address": "Cra. 15 #124-30, Bogotá",
                "phone": "+57 300 987 6543",
                "website": "https://www.dentisalud.com.co",  # Web profesional
                "rating": 4.8,
                "user_ratings_total": 350,
                "niche": niche
            }
        ]
        
    # Ferreterías / Construcción
    elif "ferret" in niche_lower or "construc" in niche_lower:
        return [
            {
                "place_id": "mock_ferre_1",
                "name": "Ferretería El Tornillo Bogotá",
                "address": "Cra. 24 #12-45, Paloquemao, Bogotá",
                "phone": "+57 315 222 3344",
                "website": None,  # Sin sitio web
                "rating": 4.5,
                "user_ratings_total": 45,
                "niche": niche
            },
            {
                "place_id": "mock_ferre_2",
                "name": "Ferretería y Eléctricos Suba",
                "address": "Cl. 145 #91-30, Suba, Bogotá",
                "phone": "+57 601 685 9900",
                "website": "https://ferreteriayelectricossuba.com",  # Tiene web, pero obsoleta (sin ecommerce ni automatización)
                "rating": 4.0,
                "user_ratings_total": 12,
                "niche": niche
            }
        ]
        
    # Restaurantes / Cafés
    else:
        return [
            {
                "place_id": "mock_rest_1",
                "name": "Café Cultor San Felipe",
                "address": "Cl. 74a #20c-12, Barrios Unidos, Bogotá",
                "phone": "+57 310 555 1234",
                "website": "https://www.cafecultor.co",
                "rating": 4.7,
                "user_ratings_total": 120,
                "niche": niche
            },
            {
                "place_id": "mock_rest_2",
                "name": "Restaurante Sazón Casero Chapinero",
                "address": "Cra. 13 #57-42, Chapinero, Bogotá",
                "phone": "+57 601 234 5678",
                "website": None,  # Sin sitio web -> ¡Súper prospecto!
                "rating": 3.9,
                "user_ratings_total": 24,
                "niche": niche
            },
            {
                "place_id": "mock_rest_3",
                "name": "Panadería y Pastelería La Especial",
                "address": "Av. Caracas #45-10, Bogotá",
                "phone": None,
                "website": "http://laespecialpan.wixsite.com/pasteleria",  # Wix gratis -> Prospecto Web profesional
                "rating": 4.1,
                "user_ratings_total": 19,
                "niche": niche
            }
        ]
