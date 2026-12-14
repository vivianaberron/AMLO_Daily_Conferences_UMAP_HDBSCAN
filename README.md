# AMLO Daily Press Conferences (2018–2024): Semantic Clustering & Interactive Network Deployment

Repository for processing, clustering, and visually exploring transcripts from Andrés Manuel López Obrador's daily morning press conferences (*"Las Mañaneras"*) using sentence embeddings, **UMAP**, **HDBSCAN**, and interactive network graphs deployed via **Retina**.

Rather than treating the corpus through a single ideological lens, this repository provides a modular pipeline to inspect topical structure over time, export co-occurrence networks, and browse relational graph views interactively.

## Overview

The project processes monthly transcript files across the presidential period (2018–2024) to support both exploratory topic discovery and structural network analysis:

* **Unsupervised semantic clustering:** Segments monthly conference texts, computes sentence embeddings with `SentenceTransformer` (`all-MiniLM-L6-v2`), projects vectors into a lower-dimensional space with **UMAP** (`n_components=5`, `n_neighbors=15`, `metric="cosine"`), and groups dense regions with **HDBSCAN** (retaining unclustered points as noise `-1`).
* **Topic & trend extraction:** Summarizes clusters with TF-IDF keywords and spaCy noun chunks, exporting structured JSON outputs and time-series topic frequency matrices.
* **Network filtering & Retina deployments:** Builds and filters node/edge CSVs (computing degree, betweenness centrality, and modularity communities) for interactive exploration in **Retina**.

## Interactive Retina Graph Deployments

Explore the semantic network across complementary structural views:

* **Weight View (Lexical Prominence & Co-occurrence Strength):** Highlights frequently occurring terms and strong co-occurrence ties across the network.  
  * Deployment URL: `https://ouestware.gitlab.io/retina/beta/#/graph/?url=https%3A%2F%2Fgist.githubusercontent.com%2Fvivianaberron%2Fcd5822d94d79a267091ae57ba7de8845%2Fraw%2Fa6037b5a63eb9536da2b9c0caa7708f4c85f7639%2Fnetwork-7fe6f373-656.gexf&nr=0.522&er=0.891&lt=1.326&le=22`
* **Betweenness Centrality View (Bridging & Inter-Cluster Mediation):** Emphasizes nodes that connect otherwise distinct semantic communities.  
  * Deployment URL: `https://ouestware.gitlab.io/retina/beta/#/graph/?url=https%3A%2F%2Fgist.githubusercontent.com%2Fvivianaberron%2F2b1204502783411faeb3b8bb7147ecf9%2Fraw%2Fccb4f6fae4b2c8adbae121524c600ee2f905d837%2Fnetwork-ffeb239e-77f.gexf&nr=0.826&er=1.043&lt=3.453&ls=8&le=13`
* **Third View — `Degree / [Confirm Parameter Name]`:** Captures direct connectivity / structural positioning within the graph.  
  * Deployment URL: `https://ouestware.gitlab.io/retina/beta/#/graph/?url=https%3A%2F%2Fgist.githubusercontent.com%2Fvivianaberron%2Fefdd190c0a76ca2b294b29aa3b235838%2Fraw%2F9d3134ecd7a26a912f77d5114dd446474202bf94%2Fnetwork-61c7ffd6-ce9.gexf&nr=0.805&er=1.413&lt=2.715&le=22`

> **Visuals tip:**
> <img width="1430" height="694" alt="Screenshot 2026-12-14 at 5 21 35 p m" src="https://github.com/user-attachments/assets/44370880-1cd8-485b-8f96-6087af191601" />
<img width="1434" height="694" alt="Screenshot 2026-12-14 at 5 24 58 p m" src="https://github.com/user-attachments/assets/84d58939-f1b1-4437-9086-e8e71f3f9c2c" />
<img width="1423" height="700" alt="Screenshot 2026-12-14 at 5 26 18 p m" src="https://github.com/user-attachments/assets/14bf4ae9-8851-42fa-bee4-aaf4a817c8e9" />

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
