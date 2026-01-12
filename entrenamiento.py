# -*- coding: utf-8 -*-
"""
Created on Sat Jan 10 15:46:13 2026

@author: lap
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score
import joblib # Para guardar el cerebro entrenado

# --- CONFIGURACIÓN ---
INPUT_CSV = "datos_toluca_entrenamiento.csv"
MODEL_FILENAME = "modelo_prediccion_toluca.pkl"

print("🧠 INICIANDO FASE 3: Entrenamiento del Modelo de IA...")

# 1. Cargar los datos
print(f"📂 Leyendo datos de experiencia ({INPUT_CSV})...")
df = pd.read_csv(INPUT_CSV)

# 2. Pre-procesamiento (Traducción para la máquina)
# Las IAs no entienden texto como "rain", entienden números.
print("⚙️  Traduciendo datos a lenguaje matemático...")

# Mapeo manual para tener control total
# clear=0, rain=1, fog=2
clima_map = {'clear': 0, 'rain': 1, 'fog': 2}
df['clima_code'] = df['clima'].map(clima_map)

# Variables que usaremos para predecir (FEATURES)
X = df[['distancia_metros', 'limite_velocidad', 'hora', 'es_quincena', 'clima_code']]

# Lo que queremos adivinar (TARGET)
y = df['tiempo_viaje_segundos']

# 3. Separar datos: 80% para estudiar (Train), 20% para el examen final (Test)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# 4. Entrenar el Modelo (Random Forest)
# Usamos Random Forest porque captura muy bien reglas no lineales (como el tráfico de hora pico)
print("🏋️‍♂️ Entrenando el cerebro (esto puede tardar unos segundos)...")
model = RandomForestRegressor(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

# 5. Evaluación (El Examen)
print("📝 Evaluando precisión del modelo...")
predicciones = model.predict(X_test)

# Error Medio Absoluto (MAE): En promedio, ¿cuántos segundos nos equivocamos?
mae = mean_absolute_error(y_test, predicciones)
r2 = r2_score(y_test, predicciones)

print(f"\n📊 RESULTADOS DEL ENTRENAMIENTO:")
print(f"   -> Margen de error promedio: +/- {round(mae, 2)} segundos")
print(f"   -> Precisión (R2 Score): {round(r2 * 100, 2)}% (¡Arriba de 90% es excelente!)")

# 6. Guardar el modelo
joblib.dump(model, MODEL_FILENAME)
print(f"\n💾 IA Guardada en: {MODEL_FILENAME}")

# --- PRUEBA EN VIVO ---
print("\n🤖 PRUEBA RÁPIDA DE PREDICCIÓN:")
print("Situación: Viaje de 500m, Límite 50km/h, a las 6:00 PM (Hora Pico), con NIEBLA.")

# Input de prueba (mismos datos que X: distancia, vel, hora, quincena, clima_code)
# Niebla = 2
input_prueba = pd.DataFrame([[500, 50, 18, 0, 2]], 
                            columns=['distancia_metros', 'limite_velocidad', 'hora', 'es_quincena', 'clima_code'])

tiempo_predicho = model.predict(input_prueba)[0]
print(f"⏱️  La IA dice que tardarás: {round(tiempo_predicho, 1)} segundos")

# Cálculo manual para que veas si tiene sentido:
# Vel base 50km/h. Hora pico (-40%), Niebla (-45%) -> Factor 0.15 (Muy lento)
# 50 * 0.15 = 7.5 km/h -> 2 m/s. 
# 500m / 2m/s = 250 segundos aprox.
print("(Si el valor es alto, es porque detectó correctamente que la niebla + hora pico destruyen el tráfico).")