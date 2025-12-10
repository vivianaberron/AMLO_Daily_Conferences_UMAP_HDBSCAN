import spacy
from typing import List, Dict, Any
import numpy as np
from collections import Counter
from sklearn.feature_extraction.text import TfidfVectorizer
import time # Re-añadido para medir el tiempo de ejecución
import re   # Re-añadido para el segmentador de oraciones ligero
import umap
import hdbscan
from sentence_transformers import SentenceTransformer


# ============================================================
#                CARGA ÚNICA DE MODELOS PESADOS
# ============================================================

NLP = None
SENTENCE_MODEL = None

def load_models():
    """
    Inicializa los modelos pesados de NLP una sola vez para el script.
    """
    global NLP, SENTENCE_MODEL  # ← solo aquí va global

    # Evitar doble carga
    if NLP is not None:
        return

    try:
        print("[NLP] Cargando modelos spaCy y SentenceTransformer...")

        # 1. Cargar SpaCy
        NLP = spacy.load("es_core_news_md")

        # 2. Cargar Sentence-BERT
        SENTENCE_MODEL = SentenceTransformer("all-MiniLM-L6-v2", device="cpu")

        print("[NLP] Modelos cargados correctamente.")

    except Exception as e:
        print(f"[NLP] Error CRÍTICO al cargar modelos NLP: {e}")

        # NO SE USA global aquí – ya se declaró arriba
        NLP = None
        SENTENCE_MODEL = None

# ============================================================
#           SPLIT DE ORACIONES SIN SPAcY (SOLUCIÓN A LÍMITE DE TEXTO)
# ============================================================

def _naive_sentence_split(text: str) -> List[str]:
    """
    Separador de 'oraciones' ligero que NO usa spaCy sobre el texto completo.
    Esto soluciona el error 'Text of length X exceeds maximum of 1000000'.
    """
    # 1. Dividir por saltos de línea (párrafos)
    pieces = re.split(r'\n+', text)
    sentences: List[str] = []
    
    # 2. Dividir cada párrafo por puntuación final
    for piece in pieces:
        piece = piece.strip()
        if not piece:
            continue
        # Split por punto, signo de interrogación o exclamación, seguido de uno o más espacios.
        subsents = re.split(r'(?<=[\.!?])\s+', piece)
        for s in subsents:
            s = s.strip()
            if s:
                sentences.append(s)
    return sentences


# ============================================================
#           FUNCIÓN DE DESCUBRIMIENTO NO SUPERVISADO (UMAP → HDBSCAN)
# ============================================================

def get_most_representative_phrases_unsupervised(
    sentences: List[str],
    min_cluster_size: int = 15
) -> Dict[str, Dict[str, Any]]:
    """
    Descubre temas mediante clustering semántico usando UMAP (reducción) y HDBSCAN (agrupación).
    """

    if not sentences or SENTENCE_MODEL is None or NLP is None:
        return {}

    n = len(sentences)
    print(f"[NLP] Clustering no supervisado para {n} oraciones relevantes...")

    # 1. Generación de embeddings semánticos
    print("[NLP] Generando embeddings...")
    embeddings = SENTENCE_MODEL.encode(sentences, show_progress_bar=False)
    embeddings = np.asarray(embeddings, dtype=np.float32)

    # 2. Reducción de dimensionalidad con UMAP (cosine)
    try:
        print("[NLP] Aplicando UMAP (métrica coseno)...")
        reducer = umap.UMAP(
            n_neighbors=15,
            n_components=5,
            metric="cosine",
            random_state=42,
            low_memory=True,
        )
        umap_embeddings = reducer.fit_transform(embeddings)
    except Exception as e:
        print(f"[NLP] Error en UMAP: {e}")
        return {"error": "Error de UMAP: datos insuficientes o vectorización fallida."}

    # 3. Clustering con HDBSCAN en el espacio reducido
    try:
        print("[NLP] Ejecutando HDBSCAN sobre el espacio UMAP...")
        clusterer = hdbscan.HDBSCAN(
            min_cluster_size=min_cluster_size,
            metric="euclidean", # Usar métrica euclidiana en el espacio reducido
            cluster_selection_method="eom",
        )
        clusterer.fit(umap_embeddings)
        labels = clusterer.labels_
    except Exception as e:
        print(f"[NLP] Error en el clustering HDBSCAN: {e}")
        return {"error": f"Error de clustering HDBSCAN: {e}"}

    unique_clusters = set(labels) - {-1}
    topic_results: Dict[str, Dict[str, Any]] = {}

    # Caso: solo ruido / un solo tema no separable
    if not unique_clusters:
        return {
            "Tópico Único/No Agrupable": {
                "Conteo_Oraciones": len(sentences),
                "Palabras_Clave_Auto_Descubiertas": [
                    "No se encontraron tópicos significativamente distintos (posible tema dominante o ruido)."
                ],
                "Sujetos_y_Objetos_Dominantes (Noun Chunks)": [],
            }
        }

    # 4. Procesamiento con spaCy de todas las oraciones
    print("[NLP] Procesando oraciones con spaCy para extraer noun chunks...")
    # Usamos NLP.pipe sobre las oraciones segmentadas y filtradas
    sentence_docs = list(NLP.pipe(sentences, disable=["ner", "tagger"]))

    # 5. Procesamiento por tópico
    for i, cluster_id in enumerate(sorted(unique_clusters)):
        indices = np.where(labels == cluster_id)[0]
        cluster_sentences = [sentences[j] for j in indices]
        cluster_docs = [sentence_docs[j] for j in indices]

        # a) Palabras clave (TF-IDF por cluster)
        if len(cluster_sentences) < 2:
            topic_words = ["Cluster muy pequeño para TF-IDF"]
        else:
            try:
                vectorizer = TfidfVectorizer(
                    stop_words=list(NLP.Defaults.stop_words),
                    max_df=0.8,
                )
                X = vectorizer.fit_transform(cluster_sentences)
                feat_names = vectorizer.get_feature_names_out()
                centroid = X.mean(axis=0).A1
                top_idx = centroid.argsort()[-5:][::-1]
                topic_words = [feat_names[idx] for idx in top_idx]
            except Exception as e:
                topic_words = [f"Error al calcular TF-IDF: {e}"]

        # b) Noun chunks (sujetos / objetos)
        noun_chunks = [
            chunk.text.strip()
            for doc in cluster_docs
            for chunk in doc.noun_chunks
        ]
        count_chunks = Counter(noun_chunks)
        top_chunks = [
            f"'{chunk}' ({count} veces)"
            for chunk, count in count_chunks.most_common(5)
        ]

        topic_results[f"Tópico {i+1} (ID {cluster_id})"] = {
            "Conteo_Oraciones": len(cluster_sentences),
            "Palabras_Clave_Auto_Descubiertas": topic_words,
            "Sujetos_y_Objetos_Dominantes (Noun Chunks)": top_chunks,
        }

    print(f"[NLP] Clustering finalizado. Se detectaron {len(topic_results)} tópicos.")
    return topic_results


# ============================================================
#               PIPELINE COMPLETO ORQUESTADO
# ============================================================

def run_unsupervised_pipeline(text: str) -> Dict[str, Any]:
    """
    Orquesta:
    1) Separación de oraciones (Splitter Ligero)
    2) Filtrado por longitud (ruido)
    3) UMAP → HDBSCAN
    4) Cálculo de métricas y estructura final
    """

    if NLP is None or SENTENCE_MODEL is None:
        return {
            "error": "Modelos NLP no disponibles. Ejecute load_models() y verifique la instalación."
        }

    start_time = time.time()
    
    # 1) Separar oraciones SIN usar NLP(text)
    all_sentences = _naive_sentence_split(text)
    total_sentences = len(all_sentences)

    # 2) Filtrar ruido: oraciones muy cortas
    relevant = [s for s in all_sentences if len(s) > 25]
    relevant_count = len(relevant)

    if relevant_count < 15:
        # Usamos raise para forzar la captura del error en el script principal
        raise ValueError(f"Corpus insuficiente. Se requieren mínimo 15 oraciones relevantes; se encontraron {relevant_count}.")

    # 3) Clustering no supervisado (UMAP → HDBSCAN)
    topic_results = get_most_representative_phrases_unsupervised(relevant)

    if "error" in topic_results:
        return topic_results
        
    if not topic_results:
        return {
            "error": "El clustering HDBSCAN no identificó tópicos significativos (todos fueron clasificados como ruido)."
        }

    # 4) Métricas generales y armado de estructura final
    total_topics_sentences = sum(
        t["Conteo_Oraciones"] for t in topic_results.values()
    )
    end_time = time.time()
    duration = round(end_time - start_time, 2)


    final_topics: Dict[str, Dict[str, Any]] = {}
    for name, data in topic_results.items():
        pct = (
            data["Conteo_Oraciones"] / total_topics_sentences * 100
            if total_topics_sentences
            else 0.0
        )

        final_topics[name] = {
            "Porcentaje_Aparicion": f"{pct:.2f}%",
            "Palabras_Clave_Auto_Descubiertas": data["Palabras_Clave_Auto_Descubiertas"],
            "Sujetos_y_Objetos_Dominantes": data[
                "Sujetos_y_Objetos_Dominantes (Noun Chunks)"
            ],
        }

    return {
        "Metricas_Generales": {
            "Tiempo_Procesamiento_seg": str(duration),
            "Total_Oraciones_Documento": str(total_sentences),
            "Oraciones_Analizadas": str(relevant_count),
            "Clusters_Encontrados": str(len(final_topics))
        },
        "Temas_Dominantes_Auto_Descubiertos": final_topics,
        "Justificacion_Metodologica": (
            "Análisis no supervisado (UMAP + HDBSCAN) sobre un corpus pre-segmentado, "
            "maximizando la eficiencia y evitando límites de memoria de spaCy."
        ),
    }