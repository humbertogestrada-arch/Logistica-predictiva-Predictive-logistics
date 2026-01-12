# Logistica-predictiva-Predictive-logistics
MVP for B2B route optimization using NetworkX and Random Forest. / PMV para optimizacion de rutas usando NetworkX y Random Forest para Negocios.

# Sistema de Navegación Logística Predictiva (MVP) 

Prototipo funcional diseñado para optimizar rutas de última milla en Toluca, integrando variables exógenas (clima, tráfico estacional) para superar a la navegación reactiva tradicional.

## Objetivo
Reducir tiempos de traslado y proteger la integridad de la carga en contextos B2B, evitando rutas con alto riesgo de saturación predecible.

## Stack Tecnológico
* **Python 3.9**
* **Geoespacial:** `OSMnx`, `NetworkX` (Teoría de Grafos).
* **Machine Learning:** `Scikit-Learn` (Random Forest Regressor).
* **Visualización:** `Streamlit`, `Folium`.

## Arquitectura
1.  **Ingeniería de Datos:** Extracción de topología vial de Toluca (~69k aristas).
2.  **Simulación:** Generación de dataset sintético con penalizaciones por niebla y días de pago.
3.  **Modelado:** Random Forest entrenado para predecir "Factor de Congestión".
4.  **Ruteo:** Algoritmo de Dijkstra modificado con pesos dinámicos basados en la predicción del modelo.

## Resultados (KPIs)
* **Ahorro de Tiempo:** 8.7% (aprox 6.1 min/trayecto) vs ruta estándar.
* **Validación:** Simulación exitosa en escenarios de "Niebla + Hora Pico".

## Cómo correr este proyecto (Dada la confidencialidad de algunos segmentos del codigo, por favor contactarme para mas referencias). Correrlo directo no funcionará.
```bash
pip install -r requirements.txt
streamlit run src/main.py
