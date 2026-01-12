import streamlit as st
import osmnx as ox
import networkx as nx
import pandas as pd
import joblib
from streamlit_folium import st_folium
import folium

# --- CONFIGURACIÓN DE LA PÁGINA ---
st.set_page_config(layout="wide", page_title="Logística Predictiva MVP")

# --- TITULO Y DISCLAIMER ---
st.title("🚛 Sistema de Navegación Logística Predictiva (MVP)")

st.warning("""
**⚠️ NOTA DE SIMULACIÓN Y RESTRICCIONES TÉCNICAS**
Este sistema es un **Prototipo Funcional (MVP)**. 
- **Datos:** El tráfico histórico ha sido generado sintéticamente para Toluca.
- **Modelo:** Inteligencia Artificial basada en Random Forest.
- **Objetivo:** Demostrar el impacto de variables exógenas (Niebla, Hora Pico) en el ruteo.
""")

# --- BARRA LATERAL (CONTROLES) ---
st.sidebar.header("🛠️ Configuración del Escenario")

hora = st.sidebar.slider("Hora del Día", 0, 23, 18, help="18:00 = 6 PM (Hora Pico)")
clima = st.sidebar.selectbox("Condición Climática", 
                             ["Despejado", "Lluvia", "Niebla Intensa"],
                             index=2) # Default Niebla
es_quincena = st.sidebar.checkbox("¿Es Quincena?", value=True)

# Mapeo de inputs para la IA
clima_map = {"Despejado": 0, "Lluvia": 1, "Niebla Intensa": 2}
clima_code = clima_map[clima]

# --- CARGA DE RECURSOS ---
@st.cache_resource
def cargar_recursos():
    # Cargar archivos locales
    G = ox.load_graphml("grafo_toluca.graphml")
    model = joblib.load("modelo_prediccion_toluca.pkl")
    
    # 1. Asegurar Lat/Lon (GPS) para el mapa web
    if G.graph.get('crs') != 'epsg:4326':
        G = ox.project_graph(G, to_crs='epsg:4326')
    
    # 2. Limpieza de grafo (quitar islas desconectadas)
    try:
        G = ox.utils_graph.get_largest_component(G, strongly=True)
    except:
        pass
        
    return G, model

with st.spinner('Cargando mapa de Toluca y Cerebro Digital...'):
    G, model = cargar_recursos()

# --- LÓGICA DE RUTEO ---
ORIGEN = (19.2925, -99.6050)
DESTINO = (19.2830, -99.6500)

# 1. Preparar datos para predicción
edge_data = []
keys = []
for u, v, k, d in G.edges(keys=True, data=True):
    try:
        raw_speed = str(d.get('maxspeed', 40))
        s = float(raw_speed.replace('[','').replace(']','').replace("'", "").split(',')[0])
    except:
        s = 40.0
    
    edge_data.append({
        'distancia_metros': float(d.get('length', 10)),
        'limite_velocidad': s,
        'hora': hora,
        'es_quincena': 1 if es_quincena else 0,
        'clima_code': clima_code
    })
    keys.append((u, v, k))

# 2. IA Predice
df_features = pd.DataFrame(edge_data)
tiempos = model.predict(df_features)

# 3. Asignar Costos al Grafo
for i, (u, v, k) in enumerate(keys):
    G[u][v][k]['costo_ia'] = float(tiempos[i])
    # Costo Normal (Distancia / Vel)
    dist = df_features.iloc[i]['distancia_metros']
    vel = df_features.iloc[i]['limite_velocidad'] / 3.6
    G[u][v][k]['costo_normal'] = dist / max(vel, 1.0)

# 4. Calcular Rutas
orig_node = ox.distance.nearest_nodes(G, ORIGEN[1], ORIGEN[0])
dest_node = ox.distance.nearest_nodes(G, DESTINO[1], DESTINO[0])

try:
    ruta_normal = nx.shortest_path(G, orig_node, dest_node, weight='costo_normal')
    ruta_ia = nx.shortest_path(G, orig_node, dest_node, weight='costo_ia')
except nx.NetworkXNoPath:
    st.error("No se encontró ruta posible entre estos puntos.")
    st.stop()

# 5. Métricas
t_normal = nx.path_weight(G, ruta_normal, weight='costo_ia') / 60
t_ia = nx.path_weight(G, ruta_ia, weight='costo_ia') / 60
ahorro = t_normal - t_ia
porcentaje = (ahorro / t_normal) * 100 if t_normal > 0 else 0

# --- INTERFAZ GRÁFICA ---

col1, col2, col3 = st.columns(3)
col1.metric("Tiempo Ruta Waze (Est.)", f"{round(t_normal, 1)} min")
col2.metric("Tiempo Ruta IA (Est.)", f"{round(t_ia, 1)} min")
col3.metric("Ahorro Estimado", f"{round(ahorro, 1)} min", delta=f"{round(porcentaje, 1)}%")

st.subheader(f"Visualización: {clima} + Hora {hora}:00")

# --- MAPA (CORRECCIÓN OSMNX 2.0) ---
# Creamos el mapa base
m = folium.Map(location=[19.2900, -99.6300], zoom_start=13, tiles='CartoDB dark_matter')

# Función auxiliar para dibujar rutas manualmente
def dibujar_ruta(grafo, ruta, mapa, color, tooltip):
    # Obtener nodos y sus coordenadas (y=lat, x=lon)
    route_nodes = [grafo.nodes[node] for node in ruta]
    route_coords = [(node['y'], node['x']) for node in route_nodes]
    # Dibujar polilínea
    folium.PolyLine(
        route_coords, 
        color=color, 
        weight=4, 
        opacity=0.8,
        tooltip=tooltip
    ).add_to(mapa)

# Dibujamos las dos rutas usando la nueva función
dibujar_ruta(G, ruta_normal, m, 'red', f"Ruta Normal ({round(t_normal, 1)} min)")
dibujar_ruta(G, ruta_ia, m, '#00ff00', f"Ruta IA ({round(t_ia, 1)} min)")

# Marcadores de Inicio/Fin
folium.Marker(ORIGEN, popup="Origen", icon=folium.Icon(color="white", icon="play")).add_to(m)
folium.Marker(DESTINO, popup="Destino", icon=folium.Icon(color="white", icon="flag")).add_to(m)

# Renderizar mapa en Streamlit
st_folium(m, width=1200, height=600)