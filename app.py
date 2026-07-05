import streamlit as st
import pandas as pd
import urllib.parse
from datetime import datetime
import os

from agent.database import init_db, save_lead, get_all_leads, update_lead_status
from agent.maps_client import search_businesses
from agent.web_analyzer import analyze_website
from agent.evaluator import evaluate_prospect
from agent.seo_auditor import run_seo_audit, run_seo_comparison

# Inicializar Base de Datos SQLite
init_db()

# Configuración de página
st.set_page_config(
    page_title="Luminn-tech - Suite Comercial e Inteligencia SEO",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Estilo CSS personalizado para apariencia premium
st.markdown("""
<style>
    /* Estilo del contenedor principal */
    .main {
        background-color: #0d1117;
        color: #c9d1d9;
    }
    
    /* Gradiente del Título principal */
    .main-title {
        font-size: 2.8rem;
        font-weight: 800;
        background: linear-gradient(90deg, #10b981 0%, #3b82f6 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.2rem;
    }
    
    .subtitle {
        color: #8b949e;
        font-size: 1.1rem;
        margin-bottom: 2rem;
    }
    
    /* Tarjetas de Leads */
    .lead-card {
        background-color: #161b22;
        border: 1px solid #30363d;
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 15px;
        transition: transform 0.2s, border-color 0.2s;
    }
    .lead-card:hover {
        transform: translateY(-2px);
        border-color: #10b981;
    }
    
    /* Contenedor del Reporte SEO */
    .seo-container {
        background-color: #161b22;
        border: 1px solid #30363d;
        border-radius: 12px;
        padding: 25px;
        margin-top: 20px;
        margin-bottom: 20px;
    }
    
    /* Insignias de recomendación (Badges) */
    .badge {
        padding: 4px 10px;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 600;
        display: inline-block;
        margin-bottom: 10px;
    }
    .badge-dev { background-color: rgba(59, 130, 246, 0.2); color: #60a5fa; border: 1px solid #3b82f6; }
    .badge-seo { background-color: rgba(168, 85, 247, 0.2); color: #c084fc; border: 1px solid #a855f7; }
    .badge-mkt { background-color: rgba(245, 158, 11, 0.2); color: #fbbf24; border: 1px solid #f59e0b; }
    .badge-aut { background-color: rgba(16, 185, 129, 0.2); color: #34d399; border: 1px solid #10b981; }
    
    /* Badges de Prioridad */
    .prio-badge {
        padding: 2px 8px;
        border-radius: 4px;
        font-size: 0.75rem;
        font-weight: bold;
    }
    .prio-high { background-color: rgba(239, 68, 68, 0.2); color: #f87171; border: 1px solid #ef4444; }
    .prio-medium { background-color: rgba(245, 158, 11, 0.2); color: #fbbf24; border: 1px solid #f59e0b; }
    .prio-low { background-color: rgba(59, 130, 246, 0.2); color: #60a5fa; border: 1px solid #3b82f6; }

    /* Cajas métricas premium */
    .metric-box {
        background-color: #0d1117;
        border: 1px solid #30363d;
        border-radius: 8px;
        padding: 15px;
        text-align: center;
    }
    .metric-box h4 {
        margin: 0 0 5px 0;
        color: #8b949e;
        font-size: 0.9rem;
    }
    .metric-box div {
        font-size: 2.2rem;
        font-weight: 800;
        color: #10b981;
    }
    
    /* Botones de acción */
    .wa-button {
        background-color: #25d366;
        color: white !important;
        text-decoration: none;
        padding: 8px 16px;
        border-radius: 8px;
        font-weight: bold;
        display: inline-flex;
        align-items: center;
        gap: 8px;
        margin-top: 10px;
        transition: background-color 0.2s;
    }
    .wa-button:hover {
        background-color: #128c7e;
    }
</style>
""", unsafe_allow_html=True)

# --- SIDEBAR (Configuración & Estado de las Keys) ---
with st.sidebar:
    st.image("https://img.icons8.com/color/96/artificial-intelligence.png", width=70)
    st.markdown("<h2 style='color:#10b981;'>Luminn-tech Suite</h2>", unsafe_allow_html=True)
    st.markdown("Plataforma de prospección comercial e inteligencia SEO con Inteligencia Artificial.")
    
    st.divider()
    
    # Comprobar estado de credenciales
    gemini_key = os.getenv("GEMINI_API_KEY", "")
    maps_key = os.getenv("GOOGLE_MAPS_API_KEY", "")
    
    st.subheader("🔑 Estado de Credenciales")
    
    if not gemini_key or gemini_key.startswith("tu_api_key"):
        st.error("❌ Gemini API Key: NO configurada (Usando simulación inteligente)")
    else:
        st.success("✅ Gemini API: Activa (Cerebro real)")
        
    if not maps_key or maps_key.startswith("tu_api_key"):
        st.warning("⚠️ Google Maps: NO configurada (Usando simulación de Bogotá)")
    else:
        st.success("✅ Google Maps: Activa (Buscador real)")
        
    st.info("💡 Tus claves están guardadas de forma segura y local en tu archivo `.env` del proyecto.")
    
    st.divider()
    st.markdown("<p style='font-size:0.8rem; color:#8b949e;'>Luminn-tech © 2026 - Bogotá, Colombia</p>", unsafe_allow_html=True)

# --- CABECERA PRINCIPAL ---
st.markdown("<h1 class='main-title'>Luminn-tech Commercial & SEO Suite</h1>", unsafe_allow_html=True)
st.markdown("<p class='subtitle'>Suite inteligente para prospección comercial local y auditorías SEO avanzadas (EEAT)</p>", unsafe_allow_html=True)

# --- PESTAÑAS ---
tab_search, tab_pipeline, tab_seo = st.tabs([
    "🔍 Buscar Nuevos Prospectos", 
    "📊 Pipeline / Historial Guardado",
    "📈 Auditor SEO (Luminn-SEO)"
])

# --- TAB 1: BUSCADOR DE LEADS ---
with tab_search:
    st.subheader("Iniciar Prospección de Nicho")
    st.write("El agente buscará negocios reales en Bogotá usando Google Maps, auditará sus sitios web y usará la IA para encontrar oportunidades de negocio.")
    
    col1, col2 = st.columns([3, 1])
    with col1:
        niche = st.text_input(
            "¿Qué tipo de PYME deseas buscar?", 
            placeholder="Ej: Odontólogos, Ferreterías, Veterinarias, Restaurantes, Clínicas estéticas...",
            help="Ingresa el sector o nicho de mercado en Bogotá."
        )
    with col2:
        limit = st.slider("Cantidad de prospectos a analizar", min_value=1, max_value=10, value=3)
        
    if st.button("🚀 Iniciar Búsqueda del Agente", use_container_width=True):
        if not niche:
            st.error("Por favor ingresa un nicho de negocio para buscar.")
        else:
            status_text = st.empty()
            progress_bar = st.progress(0)
            
            # Step 1: Búsqueda en Google Maps
            status_text.markdown("🌐 **Paso 1:** Consultando negocios en Google Maps (Bogotá)...")
            progress_bar.progress(15)
            businesses = search_businesses(niche, limit=limit)
            
            if not businesses:
                st.warning("No se encontraron resultados para este nicho.")
            else:
                progress_bar.progress(40)
                leads_procesados = []
                
                # Procesar cada negocio encontrado
                for idx, biz in enumerate(businesses):
                    name = biz["name"]
                    status_text.markdown(f"🔍 **Paso 2:** Auditando presencia web de **{name}**...")
                    
                    # Analizar sitio web
                    web_analysis = analyze_website(biz["website"])
                    
                    status_text.markdown(f"🧠 **Paso 3:** Agente de IA evaluando propuesta de valor para **{name}**...")
                    # Evaluar oportunidad con la IA / Gemini
                    eval_result = evaluate_prospect(biz, web_analysis)
                    
                    # Construir el registro de lead final
                    lead_record = {
                        **biz,
                        "recommended_service": eval_result.get("recommended_service", "Desarrollo Web"),
                        "ai_analysis": eval_result.get("ai_analysis", ""),
                        "sales_pitch": eval_result.get("sales_pitch", "")
                    }
                    
                    # Guardar en SQLite
                    guardado = save_lead(lead_record)
                    lead_record["nuevo_registro"] = guardado
                    
                    leads_procesados.append(lead_record)
                    
                    # Actualizar progreso
                    percent = int(40 + (idx + 1) / len(businesses) * 60)
                    progress_bar.progress(percent)
                
                status_text.success("🎉 ¡Búsqueda completada y leads calificados!")
                progress_bar.empty()
                
                # Mostrar resultados
                st.divider()
                st.subheader(f"Resultados de Prospección: {niche} en Bogotá")
                
                for lead in leads_procesados:
                    badge_class = "badge-dev"
                    service = lead["recommended_service"]
                    if service == "SEO y posicionamiento": badge_class = "badge-seo"
                    elif service == "Marketing digital": badge_class = "badge-mkt"
                    elif service == "Automatización de procesos": badge_class = "badge-aut"
                    
                    # Formatear link de WhatsApp
                    clean_phone = ""
                    if lead['phone']:
                        clean_phone = ''.join(c for c in lead['phone'] if c.isdigit() or c == '+')
                        if clean_phone.startswith('601'): # Código de Bogotá fijo
                            pass
                        elif not clean_phone.startswith('+'):
                            clean_phone = '+57' + clean_phone # Prefijo Colombia por defecto
                            
                    # Crear URL para WhatsApp Web
                    wa_url = "#"
                    if clean_phone and lead['sales_pitch']:
                        encoded_pitch = urllib.parse.quote(lead['sales_pitch'])
                        wa_url = f"https://api.whatsapp.com/send?phone={clean_phone}&text={encoded_pitch}"
                    
                    with st.container():
                        st.markdown(f"""
                        <div class="lead-card">
                            <div style="display: flex; justify-content: space-between; align-items: start;">
                                <h3>{lead['name']} {"🟢 (Nuevo Lead Guardado)" if lead.get('nuevo_registro') else "🔵 (Ya estaba en base de datos)"}</h3>
                                <span class="badge {badge_class}">{service}</span>
                            </div>
                            <p>📍 <strong>Dirección:</strong> {lead['address'] or 'No registrada'} | 📞 <strong>Teléfono:</strong> {lead['phone'] or 'No registrado'}</p>
                            <p>⭐ <strong>Calificación Maps:</strong> {lead['rating'] or 'Sin calificar'} de 5 ({lead['user_ratings_total']} opiniones)</p>
                            <p>🌐 <strong>Sitio Web:</strong> <a href="{lead['website']}" target="_blank">{lead['website'] or 'Ninguno'}</a></p>
                            <hr style="border-color:#30363d; margin:10px 0;"/>
                            <p style="color:#e6edf3;">🧠 <strong>Justificación Comercial de la IA:</strong> {lead['ai_analysis']}</p>
                            <div style="background-color:#0d1117; padding:12px; border-radius:8px; border:1px dashed #30363d; margin-top:10px;">
                                <p style="font-size:0.9rem; color:#8b949e; margin-bottom:5px;">💬 <strong>Gancho Comercial personalizado para WhatsApp/Email:</strong></p>
                                <p style="font-style:italic; font-size:0.95rem; color:#c9d1d9; margin: 0;">"{lead['sales_pitch']}"</p>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        # Botón nativo de Streamlit embebido
                        if clean_phone and lead['sales_pitch']:
                            st.markdown(f'<a href="{wa_url}" target="_blank" class="wa-button">💬 Enviar Mensaje Directo por WhatsApp</a>', unsafe_allow_html=True)
                        else:
                            st.button("⚠️ No se puede enviar por WhatsApp (Falta teléfono)", disabled=True, key=lead['place_id']+"_disable")
                        st.write("")

# --- TAB 2: PIPELINE / HISTORIAL ---
with tab_pipeline:
    st.subheader("Base de Datos Histórica de Leads")
    st.write("Gestión del pipeline comercial de las PYMEs calificadas por el Agente.")
    
    # Cargar leads de la base de datos
    leads_db = get_all_leads()
    
    if not leads_db:
        st.info("Aún no has guardado ningún lead. Realiza una búsqueda en la pestaña anterior para empezar.")
    else:
        df_leads = pd.DataFrame(leads_db)
        
        # Filtros
        col_f1, col_f2 = st.columns(2)
        with col_f1:
            nicho_filter = st.selectbox("Filtrar por Nicho:", ["Todos"] + list(df_leads['niche'].unique()))
        with col_f2:
            servicio_filter = st.selectbox("Filtrar por Servicio Recomendado:", ["Todos"] + list(df_leads['recommended_service'].unique()))
            
        # Aplicar filtros
        df_filtered = df_leads.copy()
        if nicho_filter != "Todos":
            df_filtered = df_filtered[df_filtered['niche'] == nicho_filter]
        if servicio_filter != "Todos":
            df_filtered = df_filtered[df_filtered['recommended_service'] == servicio_filter]
            
        # Reordenar y renombrar columnas para mostrar
        show_cols = ['id', 'name', 'niche', 'recommended_service', 'rating', 'phone', 'website', 'status', 'created_at']
        df_show = df_filtered[show_cols].copy()
        df_show.columns = ['ID', 'Nombre', 'Nicho', 'Servicio Sugerido', 'Rating Maps', 'Teléfono', 'Sitio Web', 'Estado', 'Fecha Escaneo']
        
        # Mostrar tabla interactiva
        st.dataframe(df_show, use_container_width=True, hide_index=True)
        
        # Acciones sobre leads individuales
        st.divider()
        st.subheader("⚙️ Cambiar Estado de Lead")
        
        col_sel, col_stat = st.columns([2, 1])
        with col_sel:
            lead_select = st.selectbox(
                "Selecciona una empresa:", 
                options=df_filtered['id'].tolist(),
                format_func=lambda x: f"{df_filtered[df_filtered['id'] == x]['name'].values[0]} (ID: {x})"
            )
        with col_stat:
            new_status = st.selectbox(
                "Nuevo Estado:",
                options=["Nuevo", "Contactado - WhatsApp", "Contactado - Email", "Reunión Agendada", "Propuesta Enviada", "Rechazado"]
            )
            
        if st.button("Actualizar Estado"):
            update_lead_status(lead_select, new_status)
            st.success(f"¡Estado del lead actualizado a '{new_status}' con éxito!")
            st.rerun()
            
        # Exportación a CSV
        st.divider()
        csv = df_filtered.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Descargar todos los prospectos filtrados en CSV",
            data=csv,
            file_name=f"pipeline_leads_luminn_tech_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv",
            use_container_width=True
        )

# --- TAB 3: AUDITOR SEO (LUMINN-SEO) ---
# --- TAB 3: AUDITOR SEO (LUMINN-SEO) ---
with tab_seo:
    st.subheader("📈 Diagnóstico de Presencia SEO y Señales EEAT")
    st.write(
        "El bot **Luminn-SEO Auditor** auditará de manera integral la página web que desees o realizará una "
        "comparativa exhaustiva side-by-side frente a tu competidor líder para mostrarte exactamente cómo superarlo en Google."
    )
    
    # Selector de Modo de Auditoría
    audit_mode = st.radio(
        "Selecciona el tipo de análisis:",
        ["Auditoría Simple (Una sola Web)", "Comparativa SEO Competitiva (Side-by-Side)"],
        horizontal=True,
        key="seo_audit_mode_radio"
    )
    
    # Función auxiliar para colores de los puntajes
    def get_score_color(score):
        if score >= 80: return "#10b981" # Verde
        elif score >= 50: return "#fbbf24" # Amarillo
        return "#ef4444" # Rojo
        
    if audit_mode == "Auditoría Simple (Una sola Web)":
        col_u1, col_u2 = st.columns([3, 2])
        with col_u1:
            seo_url = st.text_input(
                "URL de la página web a auditar:",
                placeholder="Ej: https://mi-competencia.com o mi-empresa.co",
                help="Ingresa el enlace completo de la web.",
                key="simple_seo_url_input"
            )
        with col_u2:
            seo_kw = st.text_input(
                "Palabra clave de interés a posicionar (Opcional):",
                placeholder="Ej: abogado laboral bogota, clinica dental usaquen...",
                help="El bot calculará la densidad y prominencia semántica para este término específico.",
                key="simple_seo_kw_input"
            )
            
        if st.button("📊 Iniciar Auditoría SEO IA", use_container_width=True, key="btn_run_simple_seo"):
            if not seo_url:
                st.error("Por favor ingresa una URL válida para realizar la auditoría.")
            else:
                with st.spinner("🤖 Luminn-SEO Auditor rastreando el código web, imágenes, jerarquía semántica y buscando señales EEAT..."):
                    audit_result = run_seo_audit(seo_url, seo_kw)
                    
                if "error" in audit_result:
                    st.error(f"Error al auditar la página: {audit_result['error']}")
                else:
                    st.success("🎉 ¡Auditoría SEO & EEAT completada con éxito!")
                    
                    # --- EXECUTIVE DASHBOARD ---
                    st.markdown("<div class='seo-container'>", unsafe_allow_html=True)
                    st.markdown(f"<h2>Reporte de Auditoría SEO: {urllib.parse.urlparse(seo_url).netloc}</h2>", unsafe_allow_html=True)
                    
                    # Fila de Score Cards
                    c_s1, c_s2, c_s3, c_s4 = st.columns(4)
                    with c_s1:
                        score = audit_result['seo_score']
                        st.markdown(f"<div class='metric-box'><h4>Salud SEO Global</h4><div style='color: {get_score_color(score)};'>{score}/100</div></div>", unsafe_allow_html=True)
                    with c_s2:
                        score_eeat = audit_result['eeat_score']
                        st.markdown(f"<div class='metric-box'><h4>Confianza & EEAT</h4><div style='color: {get_score_color(score_eeat)};'>{score_eeat}/100</div></div>", unsafe_allow_html=True)
                    with c_s3:
                        score_tech = audit_result['technical_score']
                        st.markdown(f"<div class='metric-box'><h4>SEO Técnico</h4><div style='color: {get_score_color(score_tech)};'>{score_tech}/100</div></div>", unsafe_allow_html=True)
                    with c_s4:
                        score_onpage = audit_result['onpage_score']
                        st.markdown(f"<div class='metric-box'><h4>SEO On-Page & Contenido</h4><div style='color: {get_score_color(score_onpage)};'>{score_onpage}/100</div></div>", unsafe_allow_html=True)
                        
                    st.write("")
                    st.markdown(f"💡 <strong>Resumen Ejecutivo:</strong> {audit_result['executive_summary']}")
                    st.markdown("</div>", unsafe_allow_html=True)
                    
                    # --- ESTRATEGIA SEO CLAVE 2026 ---
                    st.subheader("🎯 Diagnóstico Estratégico y de Visibilidad")
                    c_est1, c_est2, c_est3 = st.tabs([
                        "💡 ¿Por qué estás en este punto en Google?",
                        "🛠️ ¿Qué debes mejorar prioritariamente?",
                        "🚀 ¿Cómo implementarlo paso a paso?"
                    ])
                    with c_est1:
                        st.info(audit_result.get("why_status", "Cargando análisis..."))
                    with c_est2:
                        st.warning(audit_result.get("what_to_improve", "Cargando aspectos a mejorar..."))
                    with c_est3:
                        st.success(audit_result.get("how_to_implement", "Cargando hoja de ruta..."))
                    
                    # --- DETALLES DE LA AUDITORÍA (Accordions) ---
                    st.subheader("🔍 Desglose de Análisis SEO")
                    
                    with st.expander("👤 1. Diagnóstico de Confianza Humana (EEAT)", expanded=True):
                        st.write(audit_result['eeat_diagnosis'])
                        st.markdown("""
                        *¿Cómo interpretamos esto?* Google necesita ver factores de prueba humana para rankear con autoridad. 
                        Mencionar al equipo de trabajo con nombres y estudios reales, conectar canales de redes, un blog educativo continuado y 
                        reseñas directas de Google Business son señales críticas que demuestran que tu web no fue armada ayer.
                        """)
                        
                    with st.expander("📝 2. SEO On-Page, Contenido y Relevancia Semántica"):
                        st.write(audit_result['onpage_diagnosis'])
                        st.markdown("---")
                        st.write("📊 **Datos de Análisis Semántico Extraídos:**")
                        
                        c_sem1, c_sem2 = st.columns(2)
                        with c_sem1:
                            st.markdown("**Palabras más frecuentes en la página (Excluyendo nexos):**")
                            for word, freq in audit_result.get('_raw_data', {}).get('most_common_words', []):
                                st.write(f"- `{word}`: mencionado {freq} veces")
                            if not audit_result.get('_raw_data'):
                                st.info("Revisa las palabras clave sugeridas en el diagnóstico de arriba.")
                        with c_sem2:
                            if seo_kw:
                                st.markdown(f"**Análisis de Palabra Clave Objetivo:** `{seo_kw}`")
                                st.markdown(f"- **Menciones directas:** {audit_result.get('_raw_data', {}).get('keyword_occurrences', 'Analizado por IA')} veces.")
                                st.markdown(f"- **Densidad semántica:** {audit_result.get('_raw_data', {}).get('keyword_density_percentage', 'Optimizada')}%")
                                st.write("*La densidad semántica recomendada para Google oscila entre el 1% y el 2.5% de forma natural.*")
                            else:
                                st.info("No especificaste palabra clave objetivo para calcular densidad. El bot analizó el espectro general.")
                                
                    with st.expander("⚙️ 3. SEO Técnico e Infraestructura"):
                        st.write(audit_result['technical_diagnosis'])
                        
                    with st.expander("🏁 4. ¿Por qué te ganan en el TOP 10 de Google?"):
                        st.write(audit_result['competitor_comparison'])
                        st.write(
                            "**Estrategia de Prominencia Semántica:** Las páginas líderes utilizan herramientas como DinoRank o Semrush para hacer un mapeo de palabras co-ocurrentes y resolver "
                            "al 100% la intención de búsqueda de forma más visible que tu página."
                        )
                        
                    # --- PLAN DE ACCIÓN DE LUMINN-TECH ---
                    st.divider()
                    st.subheader("🛠️ Plan de Acción Priorizado por Luminn-tech")
                    st.write("Este plan de acción paso a paso detalla los problemas encontrados y cómo **Luminn-tech** implementará las soluciones técnicas exactas para ganar posiciones:")
                    
                    for idx, action in enumerate(audit_result['action_plan']):
                        prio = action['priority']
                        prio_class = "prio-high"
                        if prio == "Media": prio_class = "prio-medium"
                        elif prio == "Baja": prio_class = "prio-low"
                        
                        st.markdown(f"""
                        <div style='background-color:#161b22; border-left: 4px solid {get_score_color(80 if prio=="Alta" else (50 if prio=="Media" else 30))}; padding:15px; border-radius:4px; margin-bottom:10px;'>
                            <div style='display:flex; justify-content:space-between; align-items:center;'>
                                <strong>Problema #{idx+1}: {action['issue']}</strong>
                                <span class='prio-badge {prio_class}'>Prioridad {prio}</span>
                            </div>
                            <p style='margin: 10px 0 0 0; color:#8b949e;'>🛠️ <strong>Solución Luminn-tech:</strong> {action['solution']}</p>
                        </div>
                        """, unsafe_allow_html=True)
                        
                    # --- DESCARGA DE REPORTE EN MARKDOWN ---
                    st.divider()
                    report_md = f"""# REPORT DE AUDITORÍA SEO PROFESIONAL - LUMINN-TECH
Fecha de Generación: {datetime.now().strftime('%d/%m/%Y')}
Sitio Web Auditado: {seo_url}
Palabra Clave Objetivo: {seo_kw if seo_kw else 'No especificada'}

---

## 📊 CALIFICACIONES DE RENDIMIENTO
- Salud SEO Global: {audit_result['seo_score']}/100
- Confianza y EEAT: {audit_result['eeat_score']}/100
- SEO Técnico: {audit_result['technical_score']}/100
- SEO On-Page y Contenido: {audit_result['onpage_score']}/100

---

## 💡 ¿POR QUÉ SE ENCUENTRA EN ESTE PUNTO EN GOOGLE?
{audit_result.get('why_status', 'No especificado')}

---

## 🛠️ ¿QUÉ DEBE MEJORAR PRIORITARIAMENTE?
{audit_result.get('what_to_improve', 'No especificado')}

---

## 🚀 ¿CÓMO IMPLEMENTARLO PASO A PASO?
{audit_result.get('how_to_implement', 'No especificado')}

---

## 👤 1. DIAGNÓSTICO DE CONFIANZA HUMANA (EEAT)
{audit_result['eeat_diagnosis']}

---

## 📝 2. SEO ON-PAGE Y RELEVANCIA SEMÁNTICA
{audit_result['onpage_diagnosis']}

---

## ⚙️ 3. SEO TÉCNICO E INFRAESTRUCTURA
{audit_result['technical_diagnosis']}

---

## 📊 4. ANÁLISIS DE COMPETENCIA (TOP 10 GOOGLE)
{audit_result['competitor_comparison']}

---

## 🛠️ PLAN DE ACCIÓN RECOMENDADO POR LUMINN-TECH
"""
                    for idx, action in enumerate(audit_result['action_plan']):
                        report_md += f"\n### [{action['priority']}] {idx+1}. {action['issue']}\n**Solución Luminn-tech:** {action['solution']}\n"
                        
                    report_md += "\n\n---\nReporte generado de forma automatizada por la Suite de Inteligencia Comercial de Luminn-tech © 2026 - Bogotá, Colombia."
                    
                    st.download_button(
                        label="📥 Descargar Reporte de Auditoría SEO Completo (.md / Word)",
                        data=report_md.encode('utf-8'),
                        file_name=f"auditoria_seo_luminn_tech_{urllib.parse.urlparse(seo_url).netloc}.md",
                        mime="text/markdown",
                        use_container_width=True,
                        key="btn_dl_simple_report"
                    )

    elif audit_mode == "Comparativa SEO Competitiva (Side-by-Side)":
        col_c1, col_c2, col_c3 = st.columns([3, 3, 2])
        with col_c1:
            client_url = st.text_input(
                "URL de tu Cliente / Prospecto (Sitio A):",
                placeholder="Ej: https://mi-cliente.com",
                help="Ingresa el enlace del sitio de tu cliente o prospecto.",
                key="comp_client_url_input"
            )
        with col_c2:
            competitor_url = st.text_input(
                "URL del Competidor Líder (Sitio B):",
                placeholder="Ej: https://competidor-top-1.com",
                help="Ingresa el enlace del competidor líder del sector.",
                key="comp_competitor_url_input"
            )
        with col_c3:
            comp_kw = st.text_input(
                "Palabra clave objetivo:",
                placeholder="Ej: odontologia bogota",
                help="Obligatorio para realizar el contraste semántico.",
                key="comp_kw_input"
            )
            
        if st.button("🏁 Iniciar Comparativa SEO Competitiva", use_container_width=True, key="btn_run_comp_seo"):
            if not client_url or not competitor_url or not comp_kw:
                st.error("Por favor, completa las dos URLs y la palabra clave objetivo para realizar la comparación.")
            else:
                with st.spinner("🤖 Luminn-SEO Auditor analizando y comparando ambas páginas web en tiempo real..."):
                    comp_result = run_seo_comparison(client_url, competitor_url, comp_kw)
                    
                if "error" in comp_result:
                    st.error(f"Error al realizar la comparativa: {comp_result['error']}")
                else:
                    st.success("🎉 ¡Comparativa SEO Side-by-Side completada con éxito!")
                    
                    dom_c = comp_result["_raw_client"]["domain"]
                    dom_comp = comp_result["_raw_competitor"]["domain"]
                    
                    # --- BENCHMARKING DASHBOARD ---
                    st.markdown("<div class='seo-container'>", unsafe_allow_html=True)
                    st.markdown(f"<h2 style='text-align: center;'>🏆 Comparativa SEO: {dom_c} vs {dom_comp}</h2>", unsafe_allow_html=True)
                    st.write("")
                    
                    col_show_c, col_show_comp = st.columns(2)
                    with col_show_c:
                        st.markdown(f"<h3 style='color:#3b82f6; text-align:center;'>👤 Cliente: {dom_c}</h3>", unsafe_allow_html=True)
                        m_c1, m_c2 = st.columns(2)
                        with m_c1:
                            sc = comp_result['seo_score_client']
                            st.markdown(f"<div class='metric-box'><h4>Salud SEO</h4><div style='color:{get_score_color(sc)};'>{sc}/100</div></div>", unsafe_allow_html=True)
                        with m_c2:
                            sc = comp_result['eeat_score_client']
                            st.markdown(f"<div class='metric-box'><h4>Confianza EEAT</h4><div style='color:{get_score_color(sc)};'>{sc}/100</div></div>", unsafe_allow_html=True)
                        
                        st.write("")
                        m_c3, m_c4 = st.columns(2)
                        with m_c3:
                            sc = comp_result['tech_score_client']
                            st.markdown(f"<div class='metric-box'><h4>SEO Técnico</h4><div style='color:{get_score_color(sc)};'>{sc}/100</div></div>", unsafe_allow_html=True)
                        with m_c4:
                            sc = comp_result['onpage_score_client']
                            st.markdown(f"<div class='metric-box'><h4>SEO On-Page</h4><div style='color:{get_score_color(sc)};'>{sc}/100</div></div>", unsafe_allow_html=True)
                            
                    with col_show_comp:
                        st.markdown(f"<h3 style='color:#f59e0b; text-align:center;'>🔥 Competidor: {dom_comp}</h3>", unsafe_allow_html=True)
                        m_comp1, m_comp2 = st.columns(2)
                        with m_comp1:
                            sc = comp_result['seo_score_competitor']
                            st.markdown(f"<div class='metric-box'><h4>Salud SEO</h4><div style='color:{get_score_color(sc)};'>{sc}/100</div></div>", unsafe_allow_html=True)
                        with m_comp2:
                            sc = comp_result['eeat_score_competitor']
                            st.markdown(f"<div class='metric-box'><h4>Confianza EEAT</h4><div style='color:{get_score_color(sc)};'>{sc}/100</div></div>", unsafe_allow_html=True)
                        
                        st.write("")
                        m_comp3, m_comp4 = st.columns(2)
                        with m_comp3:
                            sc = comp_result['tech_score_competitor']
                            st.markdown(f"<div class='metric-box'><h4>SEO Técnico</h4><div style='color:{get_score_color(sc)};'>{sc}/100</div></div>", unsafe_allow_html=True)
                        with m_comp4:
                            sc = comp_result['onpage_score_competitor']
                            st.markdown(f"<div class='metric-box'><h4>SEO On-Page</h4><div style='color:{get_score_color(sc)};'>{sc}/100</div></div>", unsafe_allow_html=True)
                    st.markdown("</div>", unsafe_allow_html=True)
                    
                    # --- ANÁLISIS DE VISIBILIDAD GOOGLE ---
                    st.subheader("🎯 Diagnóstico de Visibilidad en Google")
                    st.info(comp_result['visibility_difference_reason'])
                    
                    # --- PITCH DE CIERRE LUMINN ---
                    st.subheader("💬 Gancho Comercial de Cierre (Exclusivo para Luminn-tech)")
                    st.markdown(f"""
                    <div style='background-color:#0d1117; padding:20px; border-radius:12px; border:1px dashed #10b981; margin-bottom:20px;'>
                        <p style='font-size:0.95rem; color:#8b949e; margin-bottom:10px;'>💡 <strong>Usa este pitch persuasivo para contactar al prospecto por WhatsApp o Email y agendar una llamada:</strong></p>
                        <p style='font-style:italic; font-size:1.05rem; color:#c9d1d9; line-height:1.6;'>"{comp_result['sales_pitch_luminn']}"</p>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Botón dinámico de WhatsApp para enviar el pitch
                    encoded_comp_pitch = urllib.parse.quote(comp_result['sales_pitch_luminn'])
                    clean_client_phone = ""
                    if comp_result["_raw_client"]["eeat_signals"]["has_phone"]:
                        clean_client_phone = comp_result["_raw_client"]["eeat_signals"].get("has_phone", "")
                    
                    wa_comp_url = f"https://api.whatsapp.com/send?text={encoded_comp_pitch}"
                    st.markdown(f'<a href="{wa_comp_url}" target="_blank" class="wa-button">💬 Copiar Pitch y Enviar por WhatsApp</a>', unsafe_allow_html=True)
                    st.write("")
                    
                    # --- COMPARATIVAS EN DETALLE (Accordions) ---
                    st.subheader("🔍 Tabla Comparativa de Factores")
                    
                    with st.expander("👤 1. Comparativa de Factores EEAT (Confianza Humana)", expanded=True):
                        st.write(comp_result['eeat_comparison'])
                        st.write("")
                        # Crear DataFrame side-by-side de EEAT
                        raw_c = comp_result["_raw_client"]
                        raw_comp = comp_result["_raw_competitor"]
                        
                        eeat_data = [
                            {"Factor de Confianza EEAT": "Página 'Sobre Nosotros'", f"Tu Cliente ({dom_c})": "✅ Sí" if raw_c["eeat_signals"]["has_about_page"] else "❌ No", f"Competidor ({dom_comp})": "✅ Sí" if raw_comp["eeat_signals"]["has_about_page"] else "❌ No"},
                            {"Factor de Confianza EEAT": "Sección de 'Contacto'", f"Tu Cliente ({dom_c})": "✅ Sí" if raw_c["eeat_signals"]["has_contact_page"] else "❌ No", f"Competidor ({dom_comp})": "✅ Sí" if raw_comp["eeat_signals"]["has_contact_page"] else "❌ No"},
                            {"Factor de Confianza EEAT": "Blog Educativo Activo", f"Tu Cliente ({dom_c})": "✅ Sí" if raw_c["eeat_signals"]["has_blog"] else "❌ No", f"Competidor ({dom_comp})": "✅ Sí" if raw_comp["eeat_signals"]["has_blog"] else "❌ No"},
                            {"Factor de Confianza EEAT": "Mención de Equipo/Especialistas", f"Tu Cliente ({dom_c})": "✅ Sí" if raw_c["eeat_signals"]["has_team"] else "❌ No", f"Competidor ({dom_comp})": "✅ Sí" if raw_comp["eeat_signals"]["has_team"] else "❌ No"},
                            {"Factor de Confianza EEAT": "Testimonios o Reseñas visibles", f"Tu Cliente ({dom_c})": "✅ Sí" if raw_c["eeat_signals"]["has_reviews_or_testimonials"] else "❌ No", f"Competidor ({dom_comp})": "✅ Sí" if raw_comp["eeat_signals"]["has_reviews_or_testimonials"] else "❌ No"},
                            {"Factor de Confianza EEAT": "Mapa de Google Maps integrado", f"Tu Cliente ({dom_c})": "✅ Sí" if raw_c["eeat_signals"]["has_google_maps"] else "❌ No", f"Competidor ({dom_comp})": "✅ Sí" if raw_comp["eeat_signals"]["has_google_maps"] else "❌ No"},
                            {"Factor de Confianza EEAT": "Teléfono de Contacto visible", f"Tu Cliente ({dom_c})": "✅ Sí" if raw_c["eeat_signals"]["has_phone"] else "❌ No", f"Competidor ({dom_comp})": "✅ Sí" if raw_comp["eeat_signals"]["has_phone"] else "❌ No"},
                            {"Factor de Confianza EEAT": "Redes Sociales detectadas", f"Tu Cliente ({dom_c})": f"🔗 {len(raw_c['eeat_signals']['social_networks'])} detectadas", f"Competidor ({dom_comp})": f"🔗 {len(raw_comp['eeat_signals']['social_networks'])} detectadas"}
                        ]
                        st.table(pd.DataFrame(eeat_data))
                        
                    with st.expander("📝 2. Comparativa de SEO On-Page y Semántica"):
                        st.write(comp_result['onpage_comparison'])
                        st.write("")
                        # Crear DataFrame side-by-side de On-Page
                        onpage_data = [
                            {"Factor On-Page": "Título SEO", f"Tu Cliente ({dom_c})": raw_c["title"] or "Sin Título", f"Competidor ({dom_comp})": raw_comp["title"] or "Sin Título"},
                            {"Factor On-Page": "Meta Descripción", f"Tu Cliente ({dom_c})": raw_c["meta_description"] or "Sin Meta", f"Competidor ({dom_comp})": raw_comp["meta_description"] or "Sin Meta"},
                            {"Factor On-Page": "Volumen de Contenido", f"Tu Cliente ({dom_c})": f"{raw_c['word_count']} palabras", f"Competidor ({dom_comp})": f"{raw_comp['word_count']} palabras"},
                            {"Factor On-Page": f"Menciones Keyword '{comp_kw}'", f"Tu Cliente ({dom_c})": f"{raw_c['keyword_occurrences']} veces", f"Competidor ({dom_comp})": f"{raw_comp['keyword_occurrences']} veces"},
                            {"Factor On-Page": "Densidad de la Keyword", f"Tu Cliente ({dom_c})": f"{raw_c['keyword_density_percentage']}%", f"Competidor ({dom_comp})": f"{raw_comp['keyword_density_percentage']}%"},
                            {"Factor On-Page": "Imágenes totales / Sin ALT", f"Tu Cliente ({dom_c})": f"{raw_c['total_images']} img / {raw_c['images_no_alt']} sin ALT", f"Competidor ({dom_comp})": f"{raw_comp['total_images']} img / {raw_comp['images_no_alt']} sin ALT"}
                        ]
                        st.table(pd.DataFrame(onpage_data))
                        
                    with st.expander("⚙️ 3. Comparativa de SEO Técnico e Infraestructura"):
                        st.write(comp_result['technical_comparison'])
                        st.write("")
                        # Crear DataFrame side-by-side de Técnico
                        tech_data = [
                            {"Factor Técnico": "Seguridad SSL (HTTPS)", f"Tu Cliente ({dom_c})": "✅ HTTPS Activo" if raw_c["ssl_enabled"] else "❌ HTTP Inseguro", f"Competidor ({dom_comp})": "✅ HTTPS Activo" if raw_comp["ssl_enabled"] else "❌ HTTP Inseguro"},
                            {"Factor Técnico": "Tiempo de respuesta", f"Tu Cliente ({dom_c})": f"{raw_c['load_time_seconds']} seg", f"Competidor ({dom_comp})": f"{raw_comp['load_time_seconds']} seg"},
                            {"Factor Técnico": "URL Amigable", f"Tu Cliente ({dom_c})": "✅ Sí" if raw_c["is_clean_url"] else "❌ No", f"Competidor ({dom_comp})": "✅ Sí" if raw_comp["is_clean_url"] else "❌ No"}
                        ]
                        st.table(pd.DataFrame(tech_data))
                        
                    # --- PLAN ESTRATÉGICO PARA SUPERAR AL COMPETIDOR ---
                    st.divider()
                    st.subheader("🛠️ Plan de Acción Estratégico: Cómo superarlos en Google")
                    st.write("Estrategia técnica y semántica diseñada por **Luminn-tech** para ganarle en el ranking orgánico a su competidor:")
                    
                    for idx, plan in enumerate(comp_result['beat_competitor_plan']):
                        prio = plan['priority']
                        prio_class = "prio-high"
                        if prio == "Media": prio_class = "prio-medium"
                        elif prio == "Baja": prio_class = "prio-low"
                        
                        st.markdown(f"""
                        <div style='background-color:#161b22; border-left: 4px solid {get_score_color(80 if prio=="Alta" else (50 if prio=="Media" else 30))}; padding:15px; border-radius:4px; margin-bottom:10px;'>
                            <div style='display:flex; justify-content:space-between; align-items:center;'>
                                <strong>Acción #{idx+1}: {plan['action']}</strong>
                                <span class='prio-badge {prio_class}'>Prioridad {prio}</span>
                            </div>
                            <p style='margin: 8px 0 0 0; color:#e6edf3;'>🎯 <strong>Por qué nos permite superar al competidor:</strong> {plan['reason_vs_competitor']}</p>
                            <p style='margin: 5px 0 0 0; color:#8b949e;'>🛠️ <strong>Solución Luminn-tech:</strong> {plan['how_luminn_implements']}</p>
                        </div>
                        """, unsafe_allow_html=True)
                        
                    # --- DESCARGA DE REPORTE DE BENCHMARKING ---
                    st.divider()
                    comp_report_md = f"""# INFORME DE BENCHMARKING Y COMPARATIVA SEO - LUMINN-TECH
Fecha de Generación: {datetime.now().strftime('%d/%m/%Y')}
Palabra Clave de Enfrentamiento: '{comp_kw}'

## 🏆 SITIÓS EN ENFRENTAMIENTO
- **SITIO A (Cliente/Prospecto):** {client_url}
- **SITIO B (Competidor Líder):** {competitor_url}

---

## 📊 CALIFICACIONES COMPARATIVAS (BENCHMARKING)

| Criterio de Salud SEO | Cliente ({dom_c}) | Competidor ({dom_comp}) |
| :--- | :---: | :---: |
| **Salud SEO Global** | {comp_result['seo_score_client']}/100 | {comp_result['seo_score_competitor']}/100 |
| **Confianza y EEAT** | {comp_result['eeat_score_client']}/100 | {comp_result['eeat_score_competitor']}/100 |
| **SEO Técnico** | {comp_result['tech_score_client']}/100 | {comp_result['tech_score_competitor']}/100 |
| **SEO On-Page y Contenido** | {comp_result['onpage_score_client']}/100 | {comp_result['onpage_score_competitor']}/100 |

---

## 🎯 DIAGNÓSTICO ESTRATÉGICO: ¿POR QUÉ HAY DIFERENCIA EN GOOGLE?
{comp_result['visibility_difference_reason']}

---

## 👤 1. COMPARATIVA DE CONFIANZA Y EEAT
{comp_result['eeat_comparison']}

---

## 📝 2. COMPARATIVA DE SEO ON-PAGE Y SEMÁNTICA
{comp_result['onpage_comparison']}

---

## ⚙️ 3. COMPARATIVA DE SEO TÉCNICO E INFRAESTRUCTURA
{comp_result['technical_comparison']}

---

## 💬 GANCHO COMERCIAL RECOMENDADO PARA CONTACTO
"{comp_result['sales_pitch_luminn']}"

---

## 🛠️ PLAN DE ACCIÓN PARA SUPERAR AL COMPETIDOR (LUMINN-TECH)
"""
                    for idx, plan in enumerate(comp_result['beat_competitor_plan']):
                        comp_report_md += f"\n### [{plan['priority']}] {idx+1}. {plan['action']}\n**Por qué supera al competidor:** {plan['reason_vs_competitor']}\n**Solución Luminn-tech:** {plan['how_luminn_implements']}\n"
                        
                    comp_report_md += "\n\n---\nReporte comparativo generado por la Suite de Inteligencia Comercial de Luminn-tech © 2026 - Bogotá, Colombia."
                    
                    st.download_button(
                        label="📥 Descargar Reporte de Benchmarking SEO Completo (.md)",
                        data=comp_report_md.encode('utf-8'),
                        file_name=f"comparativa_seo_{dom_c}_vs_{dom_comp}.md",
                        mime="text/markdown",
                        use_container_width=True,
                        key="btn_dl_comp_report"
                    )

