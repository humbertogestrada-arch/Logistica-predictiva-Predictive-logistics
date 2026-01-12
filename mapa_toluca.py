import osmnx as ox
import networkx as nx
import os

# --- CONFIGURACIÓN ---
# Usamos Toluca, zona industrial y comercial clave
LOCATION = "Toluca, Estado de México, Mexico"
GRAPH_FILENAME = "grafo_toluca.graphml"
MAP_FILENAME = "mapa_interactivo_toluca.html"

print(f"🔄 INICIANDO FASE 1: Descargando topología de {LOCATION}...")
print("    Esto puede tardar dependiendo de tu internet (aprox. 30-60 seg)...")

# 1. Descargar el Grafo (Solo calles para conducir 'drive')
try:
    G = ox.graph_from_place(LOCATION, network_type='drive')
    print("✅ Mapa descargado de OpenStreetMap.")
except Exception as e:
    print(f"❌ Error al descargar: {e}")
    # Si falla, intenta una zona más pequeña para probar:
    # LOCATION = "Centro, Toluca, Estado de México, Mexico"
    exit()

# 2. Proyectar el grafo a UTM (para medir metros reales, no grados)
G_proj = ox.project_graph(G)

# 3. Guardar el Grafo (Persistencia)
# Esto crea un archivo físico para no tener que descargar cada vez
ox.save_graphml(G_proj, GRAPH_FILENAME)
print(f"💾 Grafo guardado exitosamente como: {GRAPH_FILENAME}")

# 4. Generar Mapa Interactivo (HTML) para validar visualmente
print("🌍 Generando mapa web interactivo...")
m = ox.plot_graph_folium(G, weight=2, color="blue")
m.save(MAP_FILENAME)

print(f"🚀 FASE 1 COMPLETADA.")
print(f"   -> Archivo de sistema: {os.path.abspath(GRAPH_FILENAME)}")
print(f"   -> Mapa visual: {os.path.abspath(MAP_FILENAME)}")