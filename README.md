# Luminn-tech — Suite Comercial e Inteligencia SEO

Agencia de Growth Marketing global que combina
automatización inteligente, ingeniería web, contenidos digitales
y agentes de IA para que las marcas crezcan de forma validada,
escalable y sin depender del azar.

SERVICIOS QUE OFRECE
----------------------------------------------------------------
- Automatización de Marketing y CRM
  (flujos, autorespuestas, minería de datos, entregabilidad)
 
- Automatización Empresarial
  (RRHH, finanzas, operaciones, reportes automáticos)
 
- Integración de Sistemas y APIs
  (Meta Ads, Google Ads, CRMs, Zapier, Make, n8n, Webhooks)
 
- Implementación de Plataformas No-Code
  (Make, Zapier, Airtable, Softr, Notion, Glide)
 
- Agentes de IA Estratégicos
  (agentes para ventas, soporte, educación, e-commerce)
 
- Ingeniería Web
  (diseño, desarrollo y mantenimiento de páginas web)
 
- Contenidos Digitales
  (estrategia de contenido, reputación online, posicionamiento)
 
- Growth Marketing y Scientific Advertising
  (flujos de compra, recompra, audiencias, viralización)
 
- Consultoría y Acompañamiento Estratégico
  (métricas, aprendizajes, toma de decisiones)
 
----------------------------------------------------------------
3. METODOLOGÍA — EL CICLO DE 5 ETAPAS
----------------------------------------------------------------
01. Diagnóstico y Estrategia
    Análisis del mercado, competencia y cliente ideal.
    Diseño de la ruta digital antes de invertir un peso.
 
02. Construcción Digital
    Web, contenido, identidad digital y sistemas conectados.
    Todo desde cero, todo con propósito.
 
03. Activación y Experimentación
    Campañas, embudos y pruebas A/B controladas.
    Cada decisión respaldada por datos, no suposiciones.
 
04. Automatización y Escala
    IA, agentes y flujos automatizados 24/7.
    Escalamos lo que funciona, eliminamos lo que no.
 
05. Transformación y Liderazgo Digital
    Optimización de todos los procesos del negocio.
    La marca se convierte en referente de su industria.
 
----------------------------------------------------------------
4. TRES PILARES PRINCIPALES
----------------------------------------------------------------
- Automatización Inteligente
  (procesos, CRM, IA y flujos que trabajan solos)
 
- Ingeniería y Presencia Digital
  (web, contenido y posicionamiento que convierte)
 
- Growth Marketing Científico
  (hipótesis, datos y escala sin adivinar)
 
----------------------------------------------------------------
5. MERCADO OBJETIVO
----------------------------------------------------------------
- PYME y medianas empresas a nivel global
- Ticket mínimo objetivo: $1,000 USD/mes
- Enfoque inicial: Colombia (Bogotá) expandiéndose al mundo
- Sectores prioritarios: Comercio, Construcción, Manufactura
  (identificados por mayor brecha digital)

---

## ¿Qué hace actualmente?

- **Busca prospectos** en Google Maps por nicho (odontólogos, ferreterías, restaurantes, etc.)
- **Analiza sus sitios web** extrayendo tecnología usada, estado del sitio y contenido
- **Evalúa cada negocio con IA** para recomendarle el servicio digital más adecuado
- **Genera un pitch de ventas** listo para enviar por WhatsApp
- **Guarda los leads** en una base de datos SQLite
- **Gestiona el pipeline** comercial con estados personalizables
- **Audita el SEO** de cualquier web con métricas técnicas, de contenido y confianza (EEAT)
- **Compara dos sitios web** lado a lado para benchmarking competitivo

---

## Estructura del proyecto

```
AgentesAntigravity/
├── agent/                     # Módulo principal Python
│   ├── database.py            # Conexión y operaciones SQLite
│   ├── evaluator.py           # Evaluación de prospectos con Gemini
│   ├── maps_client.py         # Cliente de Google Maps (real o simulado)
│   ├── seo_auditor.py         # Auditoría SEO y comparativas
│   └── web_analyzer.py        # Analizador de sitios web
├── app.py                     # Interfaz Streamlit (punto de entrada)
├── leads.db                   # Base de datos SQLite (se crea sola)
├── requirements.txt           # Dependencias Python
├── .env                       # Tus API keys (no incluido en git)
├── .env.example               # Plantilla para .env
├── berrygood_agencia/         # Sitio web frontend (HTML/CSS/JS)
└── README.md                  # Este archivo
```

---

## Flujo de trabajo

### 1. Buscar prospectos
```
Usuario ingresa nicho (ej: "Odontólogos")
        │
        ▼
maps_client.py → Busca en Google Maps (o usa datos mock)
        │
        ▼
web_analyzer.py → Analiza el sitio web de cada negocio
        │
        ▼
evaluator.py → Gemini evalúa y recomienda:
                • Desarrollo Web
                • SEO y posicionamiento
                • Marketing digital
                • Automatización de procesos
        │
        ▼
database.py → Guarda el lead en SQLite
        │
        ▼
app.py → Muestra resultados con pitch para WhatsApp
```

### 2. Gestionar pipeline
```
Tab "Pipeline / Historial Guardado"
        │
        ▼
Muestra leads en tabla (filtrable por nicho/servicio)
        │
        ▼
Cambiar estado: Nuevo → Contactado → Reunión → Propuesta → Rechazado
        │
        ▼
Exportar a CSV
```

### 3. Auditoría SEO
```
Tab "Auditor SEO (Luminn-SEO)"
        │
        ├── Modo Simple: Ingresa URL → Obtén puntuaciones (SEO, EEAT, Técnico, On-Page) + plan de acción
        │
        └── Modo Comparativo: Ingresa URL cliente + URL competidor + keyword → Benchmarking lado a lado + pitch de cierre
```

---

## Cómo ejecutar

### Requisitos
- Python 3.9+
- (Opcional) API Key de [Google AI Studio](https://aistudio.google.com/) para Gemini
- (Opcional) API Key de [Google Cloud Console](https://console.cloud.google.com/) con Places API habilitada

### Instalación

```powershell
# 1. Clonar o entrar al directorio
cd C:\Users\Andrés Lázaro\Desktop\AgentesAntigravity

# 2. Crear y activar entorno virtual
python -m venv venv
.\venv\Scripts\Activate.ps1

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Configurar API keys (opcional)
# Copia .env.example a .env y edítalo con tus claves
```

### Ejecutar

```powershell
# Con el entorno virtual activado:
streamlit run app.py
```

Luego abre el navegador en `http://localhost:8501`.

> **Sin API keys**: La app funciona en modo simulación con datos de prueba de negocios reales de Bogotá. Las evaluaciones y auditorías se generan con reglas lógicas en lugar de IA.

---

## Variables de entorno (`.env`)

| Variable | Obligatoria | Descripción |
|---|---|---|
| `GEMINI_API_KEY` | No | Para evaluaciones con IA real. Sin ella, usa simulación lógica. |
| `GOOGLE_MAPS_API_KEY` | No | Para búsqueda real en Google Maps. Sin ella, usa datos mock de Bogotá. |

---

## Tecnologías usadas

- **Frontend**: Streamlit
- **IA**: Google Gemini (gemini-2.5-flash)
- **Mapas**: Google Maps Places API
- **Web scraping**: BeautifulSoup4 + requests
- **Base de datos**: SQLite
- **Entorno**: Python 3.x con pip y venv
