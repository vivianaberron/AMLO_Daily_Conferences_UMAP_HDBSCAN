# AMLO Daily Press Conferences (2018–2024): Semantic Clustering & Interactive Network Deployment

Repository for processing, clustering, and visually exploring transcripts from Andrés Manuel López Obrador's daily morning press conferences (*"Las Mañaneras"*) using sentence embeddings, **UMAP**, **HDBSCAN**, and interactive network graphs deployed via **Retina**.

Rather than treating the corpus through a single ideological lens, this repository provides a modular pipeline to inspect topical structure over time, export co-occurrence networks, and browse relational graph views interactively.

## Overview

The project processes monthly transcript files across the presidential period (2018–2024) to support both exploratory topic discovery and structural network analysis:

* **Unsupervised semantic clustering:** Segments monthly conference texts, computes sentence embeddings with `SentenceTransformer` (`all-MiniLM-L6-v2`), projects vectors into a lower-dimensional space with **UMAP** (`n_components=5`, `n_neighbors=15`, `metric="cosine"`), and groups dense regions with **HDBSCAN** (retaining unclustered points as noise `-1`).
* **Topic & trend extraction:** Summarizes clusters with TF-IDF keywords and spaCy noun chunks, exporting structured JSON outputs and time-series topic frequency matrices.
* **Network filtering & Retina deployments:** Builds and filters node/edge CSVs (computing degree, betweenness centrality, and modularity communities) for interactive exploration in **Retina**.

## Interactive Retina Graph Deployments

Explore the semantic network across three complementary structural metrics (all preserving the same spatial topology and modularity community colors):

* **[View A — Lexical Prominence & Discursive Repetition (`Weight`)](https://ouestware.gitlab.io/retina/beta/#/graph/?url=https%3A%2F%2Fgist.githubusercontent.com%2Fvivianaberron%2Fcd5822d94d79a267091ae57ba7de8845%2Fraw%2Fa6037b5a63eb9536da2b9c0caa7708f4c85f7639%2Fnetwork-7fe6f373-656.gexf&nr=0.522&er=0.891&lt=1.326&le=22):** Sizes nodes by occurrence weight, highlighting terms stabilized through systematic repetition and revealing the lexical hierarchy of the corpus.
* **[View B — Narrative Bridging & Inter-Cluster Mediation (`Betweenness Centrality`)](https://ouestware.gitlab.io/retina/beta/#/graph/?url=https%3A%2F%2Fgist.githubusercontent.com%2Fvivianaberron%2F2b1204502783411faeb3b8bb7147ecf9%2Fraw%2Fccb4f6fae4b2c8adbae121524c600ee2f905d837%2Fnetwork-ffeb239e-77f.gexf&nr=0.826&er=1.043&lt=3.453&ls=8&le=13):** Sizes nodes by betweenness centrality, surfacing "hinge" concepts that bridge distinct semantic communities and enable narrative transitions across domains (e.g., justice, economy, public policy, and collective identity).
* **[View C — Local Connectivity & Conceptual Activation (`Degree`)](https://ouestware.gitlab.io/retina/beta/#/graph/?url=https%3A%2F%2Fgist.githubusercontent.com%2Fvivianaberron%2Fefdd190c0a76ca2b294b29aa3b235838%2Fraw%2F9d3134ecd7a26a912f77d5114dd446474202bf94%2Fnetwork-61c7ffd6-ce9.gexf&nr=0.805&er=1.413&lt=2.715&le=22):** Sizes nodes by direct degree (number of immediate neighbors), identifying high-connectivity hubs (*frame cues* / conceptual triggers) that immediately activate dense associative neighborhoods.

> **Visuals tip:**
> <img width="1430" height="694" alt="Screenshot 2026-12-14 at 5 21 35 p m" src="https://github.com/user-attachments/assets/44370880-1cd8-485b-8f96-6087af191601" />
<img width="1434" height="694" alt="Screenshot 2026-12-14 at 5 24 58 p m" src="https://github.com/user-attachments/assets/84d58939-f1b1-4437-9086-e8e71f3f9c2c" />
<img width="1423" height="700" alt="Screenshot 2026-12-14 at 5 26 18 p m" src="https://github.com/user-attachments/assets/14bf4ae9-8851-42fa-bee4-aaf4a817c8e9" />

## Methodological Note on Hub Dominance (`"yo"`)

Across the network views, the first-person singular pronoun **"yo"** stands out prominently in weight, degree, and betweenness centrality[cite: 2, 5]. This reflects both linguistic properties of the corpus and pipeline design choices:

* **Pragmatic deixis in Spanish oral discourse:** Because Spanish is a *pro-drop* language where person inflection is already marked on the verb, overt uses of **"yo"** in spontaneous spoken press conferences often carry pragmatic emphasis, stance-taking, or enunciative anchoring rather than mere syntactic necessity.
* **Noun-chunk extraction & lexical fragmentation:** When extracting `noun_chunks` via `spaCy` without filtering personal pronouns or stripping leading articles/variants (e.g., *"pueblo"* vs. *"el pueblo"*, *"Poder Judicial"* vs. *"el Poder Judicial"*), uninflected pronouns like **"yo"** consolidate into a single node and naturally act as high-degree hubs and shortest-path bridges across topical clusters[cite: 3, 5].
  
## Repository Structure

```text
AMLO_Daily_Conferences_UMAP_HDBSCAN/
├── data/
│   ├── amlo_files_text/          # Monthly/period conference files (.txt / .rtf)
│   └── oppositio_n-grams_per_year/ # Annual n-gram frequency spreadsheets (.xlsx)[cite: 3]
├── pipeline/
│   └── nlp_core.py               # Sentence splitting, embeddings, UMAP, HDBSCAN, TF-IDF & noun chunks[cite: 3]
├── scripts/
│   ├── process_directory.py      # Batch runner over text files -> JSON output[cite: 3]
│   ├── analyze_topics.py         # Consolidates JSON results into CSV trend matrices[cite: 3]
│   ├── filter_network.py         # Computes graph metrics & filters nodes/edges[cite: 3]
│   ├── clean_nodes_edges.py      # Cleans exported network tables[cite: 3]
│   ├── build_opposition_subgraph.py # Optional keyword/root subgraph extractor[cite: 3]
│   ├── filter_opposition_network.py # Optional filtered opposition network script[cite: 3]
│   ├── opposition_timeseries.py  # Optional time-series script for selected terms/frames[cite: 3]
│   ├── plot_opposition_trend.py  # Plotting utility for time-series trends[cite: 3]
│   └── report_generator.py       # Generates HTML/metric reports[cite: 3]
├── results/
│   ├── networks/                 # Node and edge CSVs (full, filtered, and subgraph exports)[cite: 3]
│   ├── trends/                   # Topic frequency matrices and trend plots[cite: 3]
│   ├── dashboard/                # Topic heatmap visual[cite: 3]
│   └── reports/                  # Community detection and centrality reports[cite: 3]
└── README.md
