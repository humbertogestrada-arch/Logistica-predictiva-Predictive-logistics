import osmnx as ox
import pandas as pd
import numpy as np
import random
import os

# --- CONFIGURACIÓN ---
# Usamos el archivo que YA TIENES creado en tu carpeta
GRAPH_FILE = "grafo_toluca.graphml" 
OUTPUT_CSV = "datos_toluca_entrenamiento.csv"
NUM_SAMPLES = 10000  # Generaremos 10,000 viajes simulados

print("🔄 INICIANDO FASE 2: Creando cerebro de la IA...")

# 1. Cargar el Grafo que descargaste
if not os.path.exists(GRAPH_FILE):
    print(f"❌ ERROR: No encuentro {GRAPH_FILE}. Asegúrate de estar en la misma carpeta.")
    exit()

print(f"📂 Leyendo mapa de Toluca...")
G = ox.load_graphml(GRAPH_FILE)

# Extraer las calles (edges)
nodes, edges = ox.graph_to_gdfs(G, nodes=True, edges=True)

# 2. Limpieza de datos (Si OSM no tiene velocidad, ponemos 40km/h por defecto)
# A veces la velocidad viene como lista ['40', '50'], tomamos el primero.
def limpiar_velocidad(val):
    try:
        if isinstance(val, str):
            # Quitar corchetes y comillas
            clean = val.replace('[', '').replace(']', '').replace("'", "").split(',')[0]
            return int(clean)
        elif isinstance(val, list):
            return int(val[0])
        return int(val)
    except:
        return 40 # Velocidad por defecto si falla

if 'maxspeed' in edges.columns:
    edges['maxspeed_clean'] = edges['maxspeed'].apply(limpiar_velocidad)
else:
    edges['maxspeed_clean'] = 40

print(f"🛣️  Calles analizadas: {len(edges)}")

# --- MOTOR DE SIMULACIÓN ---
print(f"🎲 Simulando {NUM_SAMPLES} situaciones de tráfico...")

data = []
edge_ids = edges.index.tolist()

for i in range(NUM_SAMPLES):
    # Progreso visual cada 1000
    if i % 1000 == 0:
        print(f"   -> Simulando viaje {i}...")

    # A. Elegir calle al azar
    edge_id = random.choice(edge_ids)
    calle = edges.loc[edge_id]
    
    length_m = float(calle['length'])
    max_speed = float(calle['maxspeed_clean'])
    
    # B. Inventar condiciones (Inputs)
    hour = random.randint(0, 23)
    # Toluca: 60% Claro, 30% Lluvia, 10% Niebla
    weather = random.choices(['clear', 'rain', 'fog'], weights=[0.6, 0.3, 0.1])[0]
    is_payday = random.choice([0, 1]) # ¿Es quincena?
    
    # C. LÓGICA DE NEGOCIO (Aquí está el valor de tu empresa)
    factor_velocidad = 1.0 # 1.0 significa 100% de la velocidad límite
    
    # Regla 1: Hora Pico Industrial (7-9 AM y 5-7 PM)
    if (7 <= hour <= 9) or (17 <= hour <= 19):
        factor_velocidad -= 0.40 # El tráfico baja la velocidad 40%
        
    # Regla 2: Clima en Toluca
    if weather == 'rain':
        factor_velocidad -= 0.25
    elif weather == 'fog':
        factor_velocidad -= 0.45 # Niebla es muy lenta
        
    # Regla 3: Quincena
    if is_payday:
        factor_velocidad -= 0.10
        
    # Regla 4: Caos aleatorio (baches, semáforos)
    ruido = np.random.normal(0, 0.05)
    factor_velocidad += ruido
    
    # Límites (la velocidad no puede ser negativa)
    factor_velocidad = max(0.1, min(factor_velocidad, 1.2))
    
    # D. Calcular el TIEMPO REAL (Lo que queremos predecir)
    velocidad_real_kmh = max_speed * factor_velocidad
    velocidad_real_ms = velocidad_real_kmh / 3.6
    tiempo_segundos = length_m / velocidad_real_ms
    
    data.append({
        'distancia_metros': length_m,
        'limite_velocidad': max_speed,
        'hora': hour,
        'clima': weather,
        'es_quincena': is_payday,
        'factor_trafico': round(factor_velocidad, 2),
        'tiempo_viaje_segundos': round(tiempo_segundos, 2)
    })

# 3. Guardar resultados
df = pd.DataFrame(data)
df.to_csv(OUTPUT_CSV, index=False)

print("\n✅ FASE 2 COMPLETADA.")
print(f"📊 Archivo generado: {OUTPUT_CSV}")
print("   (Este archivo contiene la 'experiencia' que usaremos para entrenar la IA)")