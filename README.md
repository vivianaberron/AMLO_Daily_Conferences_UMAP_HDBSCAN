# Proyecto de Análisis Semántico del Discurso de AMLO  
**Estado del proyecto — Diciembre 2025**

---

## 🧩 1. Objetivo General

Este proyecto implementa un sistema modular, reproducible y escalable para analizar semánticamente el discurso presidencial de AMLO (mañaneras), mediante:

- Filtrado inteligente del corpus  
- Embeddings semánticos  
- Clustering no supervisado (UMAP + HDBSCAN)  
- Extracción automática de tópicos  
- Análisis temporal  
- Construcción de redes semánticas  
- Detección del campo semántico de oposición  
- Visualización en Gephi  

**Meta final:** convertir un corpus textual masivo en un panel de análisis semántico histórico.

---

## 🧩 2. Arquitectura de Directorios

```
AMLO2/
│
├── data/                   # Entradas crudas y procesadas
│   ├── txt/                # Archivos .txt originales (uno por mes)
│   ├── resultados.json     # Salida del pipeline NLP
│   ├── matriz_frecuencia_topicos.csv
│   └── networks/
│       ├── nodes.csv
│       ├── edges.csv
│       ├── filtered_nodes.csv
│       └── filtered_edges.csv
│
├── scripts/                # Scripts ejecutables
│   ├── filter_network.py
│   ├── build_opposition_subgraph.py
│   ├── opposition_timeseries.py
│   └── semantic_dashboard.py  # (futuro)
│
├── pipeline/               # Lógica NLP avanzada
│   ├── nlp_core.py
│   └── __init__.py
│
├── venv/                   # Entorno virtual
└── README.md               # Este archivo
```

---

## 🧩 3. Módulo Central: `pipeline/nlp_core.py`

Este módulo ejecuta el procesamiento semántico no supervisado para cada documento mensual.

### **Componentes Clave**

✔ **Segmentación ligera de oraciones**

Reemplaza el parser completo de spaCy con un segmentador regex para evitar:

- límite de 1M caracteres,  
- alto consumo de RAM,  
- latencia elevada.

✔ **Embeddings semánticos**

Modelo utilizado:

```
SentenceTransformer("all-MiniLM-L6-v2")
```

**Por qué:** rápido, eficiente y suficientemente preciso para clustering semántico.

✔ **Reducción de dimensionalidad con UMAP**

Parámetros:

- `n_neighbors = 15`
- `n_components = 5`
- `metric = "cosine"`
- `low_memory = True`

✔ **Clustering con HDBSCAN**

Descubre tópicos sin supervisión, detecta ruido y se ajusta a densidades variadas.

Parámetro dinámico:

```
min_cluster_size = max(5, int(0.05 * num_oraciones))
```

✔ **Extracción contextual**

Para cada cluster:

- TF-IDF de palabras clave  
- Noun chunks (sujetos/objetos)  
- Porcentaje de aparición  

✔ **Salida por documento**

Devuelve un JSON estructurado con:

- métricas de volumen,  
- tópicos y porcentajes,  
- evidencia semántica,  
- justificación metodológica.  

---

## 🧩 4. Procesamiento en Batch: `process_directory.py`

Este script:

- carga los modelos NLP una sola vez,  
- recorre todos los `.txt` en `data/txt/`,  
- ejecuta el pipeline por archivo,  
- captura errores,  
- genera un archivo final:

```
data/resultados.json
```

**Formato:**

```json
{
  "tiempo_total_ejecucion_seg": 2331.3,
  "archivos_procesados": [
      {
        "filename": "...",
        "Metricas_Generales": {...},
        "Temas_Dominantes_Auto_Descubiertos": {...},
        "Justificacion_Metodologica": "..."
      }
  ]
}
```

---

## 🧩 5. Análisis Tabular: `analyze_topics.py`

Toma el JSON y lo convierte en un DataFrame tabular consolidado.

Genera:

✔ **matriz_frecuencia_topicos.csv**

Tabla tipo:

```
| Fecha | Tópico_1_
