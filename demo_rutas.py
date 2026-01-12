import osmnx as ox
import networkx as nx
import pandas as pd
import joblib
import matplotlib.pyplot as plt

# --- CONFIGURACIÓN ---
GRAPH_FILE = "grafo_toluca.graphml"
MODEL_FILE = "modelo_prediccion_toluca.pkl"

# COORDENADAS (Toluca: Zona Industrial -> Centro)
# Aseguramos floats explícitos
ORIGEN_LAT, ORIGEN_LON = 19.2925, -99.6050
DESTINO_LAT, DESTINO_LON = 19.2830, -99.6500

# ESCENARIO: NIEBLA + HORA PICO
HORA_ACTUAL = 18 
CLIMA_ACTUAL = 2 # Niebla
ES_QUINCENA = 1

print("🚀 INICIANDO SISTEMA DE NAVEGACIÓN PREDICTIVA (V3 FIXED)")

# 1. Cargar Mapa y Cerebro
print("📂 Cargando mapa y modelo...")
G = ox.load_graphml(GRAPH_FILE)
model = joblib.load(MODEL_FILE)

# --- FIX CRÍTICO: UNIFICAR COORDENADAS ---
# Si el grafo viene proyectado (metros), lo pasamos a Lat/Lon (GPS)
# para que coincida con las coordenadas que pusiste arriba.
print("🌍 Sincronizando sistema de coordenadas...")
if G.graph.get('crs') != 'epsg:4326':
    G = ox.project_graph(G, to_crs='epsg:4326')
# ----------------------------------------

# 2. LIMPIEZA Y PREPARACIÓN
print("🔧 Preparando red vial...")
# Nos aseguramos de tener un grafo conectado (sin islas)
try:
    G = ox.utils_graph.get_largest_component(G, strongly=True)
except:
    pass # Si falla por versión, continuamos con el grafo completo

edge_data_list = []
keys_list = []

# Extraer datos de las calles
for u, v, key, data in G.edges(keys=True, data=True):
    # Limpieza robusta de velocidad
    try:
        raw_speed = str(data.get('maxspeed', '40'))
        # Truco para limpiar strings sucios tipo "['40', '50']"
        clean_speed = float(raw_speed.replace('[','').replace(']','').replace("'", "").split(',')[0])
    except:
        clean_speed = 40.0
        
    # Guardamos los datos para la IA
    edge_data_list.append({
        'distancia_metros': float(data.get('length', 10)),
        'limite_velocidad': clean_speed,
        'hora': HORA_ACTUAL,
        'es_quincena': ES_QUINCENA,
        'clima_code': CLIMA_ACTUAL
    })
    keys_list.append((u, v, key))

# 3. LA IA ENTRA EN ACCIÓN
print(f"🧠 La IA está analizando {len(edge_data_list)} calles...")
df_features = pd.DataFrame(edge_data_list)
tiempos_predichos = model.predict(df_features)

# Asignar nuevos pesos al grafo
for i, (u, v, key) in enumerate(keys_list):
    # Costo IA (Segundos predichos)
    G[u][v][key]['costo_ia'] = float(tiempos_predichos[i])
    
    # Costo Normal (Distancia / Velocidad Límite)
    dist = df_features.iloc[i]['distancia_metros']
    vel_ms = df_features.iloc[i]['limite_velocidad'] / 3.6
    G[u][v][key]['costo_normal'] = dist / max(vel_ms, 1.0) # Evitar división por 0

# 4. RUTAS
print("📍 Localizando origen y destino...")
orig_node = ox.distance.nearest_nodes(G, ORIGEN_LON, ORIGEN_LAT)
dest_node = ox.distance.nearest_nodes(G, DESTINO_LON, DESTINO_LAT)

if orig_node == dest_node:
    print("❌ ERROR PERSISTENTE: Los puntos siguen siendo iguales.")
    print("   Intenta separar más las coordenadas Lat/Lon.")
    exit()

print("⚡ Calculando comparativa...")

# Ruta Waze (Minimiza tiempo teórico ideal)
ruta_normal = nx.shortest_path(G, orig_node, dest_node, weight='costo_normal')

# Ruta IA (Minimiza tiempo real predicho con Niebla)
ruta_ia = nx.shortest_path(G, orig_node, dest_node, weight='costo_ia')

# 5. RESULTADOS (Usando función segura de NetworkX)
tiempo_normal = nx.path_weight(G, ruta_normal, weight='costo_ia') / 60
tiempo_ia = nx.path_weight(G, ruta_ia, weight='costo_ia') / 60
ahorro = tiempo_normal - tiempo_ia

print("\n" + "="*50)
print(f"🚛 REPORTE DE VIAJE: TOLUCA (NIEBLA + HORA PICO)")
print("="*50)
print(f"⏱️  Ruta Tradicional (Waze/Google): {round(tiempo_normal, 1)} min")
print(f"🧠 Ruta Predictiva (Tu Algoritmo): {round(tiempo_ia, 1)} min")
print("-" * 50)

if ahorro > 0.1:
    porcentaje = (ahorro / tiempo_normal) * 100
    print(f"✅ ¡ÉXITO! Ahorraste {round(ahorro, 1)} minutos ({round(porcentaje, 1)}%)")
    print("   La IA encontró un camino alterno que evita el bloqueo.")
else:
    print("ℹ️  Empate técnico. El tráfico está tan mal que no hay escapatoria.")
print("="*50)

# 6. VISUALIZACIÓN
print("\n🎨 Dibujando mapa...")
fig, ax = ox.plot_graph_routes(G, [ruta_normal, ruta_ia], 
                                route_colors=['red', '#00ff00'], 
                                route_linewidths=4, 
                                route_alpha=0.8,
                                node_size=0,
                                show=False, close=False)
plt.title(f"Rojo: Normal | Verde: IA\nAhorro: {round(ahorro, 1)} min", color='white')
plt.show()