# Blockchain Fraud Network Analysis

Fraud pattern detection on 203,769 real Bitcoin transactions using 
graph theory, network centrality, and interactive visualisation.

Built as part of the HNG Internship Stage 7 Data Analytics track.



## Project Summary

This project investigates suspicious transaction patterns in the 
Elliptic Bitcoin Dataset, a real-world blockchain dataset used in 
published academic research. Using network analysis techniques, 
the project maps payment flows between transactions, identifies 
structurally important nodes, and flags behaviour consistent with 
money laundering.



## Key Findings

- Analysed a network of 203,769 transactions and 234,355 payment flows
- Built a working subgraph of 10,140 nodes using ego network expansion
- Detected 99 transactions showing layering behaviour — receiving 
  from multiple sources and redistributing within the same time step
- Detected 482 transactions showing fan-out behaviour — one transaction 
  sent funds to 472 distinct destinations in a single time step
- Identified a coordinated dispersal event at time step 22 involving 
  multiple nodes simultaneously exploding outward to hundreds of wallets



## Tools and Technologies

- Python 3.14
- Pandas — data loading, cleaning, merging
- NetworkX — directed graph construction, centrality metrics
- Pyvis — interactive network visualisation
- Plotly — interactive dashboard charts
- Scikit-learn — composite risk score normalisation



## Project Structure

| File | Description |
|------|-------------|
| `stage7_analysis.ipynb` | Full analysis notebook with all outputs |
| `dashboard.py` | Python script that builds the dashboard |
| `dashboard.html` | Self-contained interactive dashboard |
| `network_graph.html` | Interactive transaction network graph |
| `compliance_report.pdf` | Business report for compliance team |



## How to Run This Project

**Step 1 — Download the dataset**

This project uses the Elliptic Bitcoin Dataset. Download it free from:
https://www.kaggle.com/datasets/ellipticco/elliptic-data-set

Place these three files in the same folder as the notebook:
- elliptic_txs_features.csv
- elliptic_txs_classes.csv
- elliptic_txs_edgelist.csv

**Step 2 — Install dependencies**
pip install pandas networkx pyvis plotly matplotlib seaborn scikit-learn jupyter

**Step 3 — Run the notebook**

Open `stage7_analysis.ipynb` in VS Code or Jupyter and run all cells.
This will generate the cleaned CSV files needed by the dashboard.

**Step 4 — Build the dashboard**
python dashboard.py

Then open `dashboard.html` in any browser.



## Dashboard Preview

The interactive dashboard includes:
- Transaction network graph with nodes coloured by class
- Top 20 riskiest nodes ranked by composite risk score
- Transaction activity chart across 49 time steps
- Class filter to isolate illicit, licit, or unknown transactions



## Compliance Report

The compliance report covers:
- Three highest-risk transactions and their suspicious behaviour
- The coordinated dispersal cluster at time step 22
- Two actionable recommendations with named owners
- Data limitations of the unlabelled dataset



## Dataset Credit

Elliptic, www.elliptic.co — 
Weber et al., "Anti-Money Laundering in Bitcoin: 
Experimenting with Graph Convolutional Networks for 
Financial Forensics", KDD 2019 Workshop.


## Author

**Chinedu Victor Ozonweke**
HNG Internship — Data Analytics Track — Stage 7
May 2026

