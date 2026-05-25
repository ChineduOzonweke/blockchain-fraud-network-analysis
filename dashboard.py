# Dashboard.py: Stage 7 Blockchain Fraud Analysis Dashboard


import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import networkx as nx
import json

# load data
centrality_df = pd.read_csv('centrality_with_risk.csv')
edges_df = pd.read_csv('cleaned_edges.csv')

# Fill any missing class values with 'unknown'
centrality_df['class'] = centrality_df['class'].fillna('unknown')

print(f"Loaded {len(centrality_df):,} nodes")
print(f"Loaded {len(edges_df):,} edges")

# Build Network Graph for Dashboard

# Get top 10 by risk score for the dashboard

top_10_ids = set(centrality_df.nlargest(10, 'risk_score')['txId'].tolist())

# Build a graph from our subgraph nodes for layout purposes
node_set = set(centrality_df['txId'].tolist())

# Filter edges to those between nodes in the centrality table
filtered_edges = edges_df[
    edges_df['txId1'].isin(node_set) & 
    edges_df['txId2'].isin(node_set)
].head(8000)   
# We cap at 8000 edges to ensure the dashboard remains responsive. 

G_viz = nx.DiGraph()
G_viz.add_nodes_from(node_set)
G_viz.add_edges_from(zip(filtered_edges['txId1'], filtered_edges['txId2']))

# Calculate node positions using spring_layout

pos = nx.spring_layout(G_viz, k=0.3, seed=42)

# Build edge lines for Plotly

edge_x, edge_y = [], []
for u, v in G_viz.edges():
    if u in pos and v in pos:
        edge_x += [pos[u][0], pos[v][0], None]
        # None creates a break between edge lines
        # Without None, all edges would connect into one continuous line
        edge_y += [pos[u][1], pos[v][1], None]

edge_trace = go.Scatter(
    x=edge_x, y=edge_y,
    mode='lines',
    line=dict(width=0.4, color='rgba(180,180,180,0.4)'),
    hoverinfo='none',
    showlegend=False,
    name='edges'
)

# Separate nodes by class into four groups
classes_order = ['illicit', 'licit', 'unknown']
class_colors = {
    'illicit': '#e74c3c',   # red
    'licit':   '#2ecc71',   # green
    'unknown': '#95a5a6'    # gray
}

node_traces = []

# Create one trace for each class (traces 0, 1, 2)
for cls in classes_order:
    class_nodes = centrality_df[
        (centrality_df['class'] == cls) & 
        (~centrality_df['txId'].isin(top_10_ids))  
        # Exclude top 10 from class traces — they get their own trace
    ]
    
    xs, ys, texts = [], [], []
    for _, row in class_nodes.iterrows():
        node = row['txId']
        if node in pos:
            xs.append(pos[node][0])
            ys.append(pos[node][1])
            texts.append(
                f"ID: {node}<br>"
                f"Class: {row['class']}<br>"
                f"Risk Score: {row['risk_score']:.4f}<br>"
                f"Betweenness: {row['betweenness']:.6f}<br>"
                f"PageRank: {row['pagerank']:.6f}"
            )
    
    node_traces.append(go.Scatter(
        x=xs, y=ys,
        mode='markers',
        marker=dict(size=6, color=class_colors[cls]),
        text=texts,
        hoverinfo='text',
        name=cls.capitalize(),
        legendgroup=cls
    ))

# Create trace 3 for top 10 riskiest nodes (orange, always visible)

top_10_x, top_10_y, top_10_text = [], [], []
for _, row in centrality_df[centrality_df['txId'].isin(top_10_ids)].iterrows():
    node = row['txId']
    if node in pos:
        top_10_x.append(pos[node][0])
        top_10_y.append(pos[node][1])
        top_10_text.append(
            f"TOP 10 RISKIEST<br>"
            f"ID: {node}<br>"
            f"Class: {row['class']}<br>"
            f"Risk Score: {row['risk_score']:.4f}"
        )

top10_trace = go.Scatter(
    x=top_10_x, y=top_10_y,
    mode='markers',
    marker=dict(size=16, color='#f39c12', 
                line=dict(width=2, color='white')),
    text=top_10_text,
    hoverinfo='text',
    name='Top 10 Riskiest',
    legendgroup='top10'
)

# Build the complete network figure

network_fig = go.Figure(
    data=[edge_trace] + node_traces + [top10_trace]
)

network_fig.update_layout(
    title=dict(
        text='Transaction Network — Orange: Top 10 Riskiest | '
             'Red: Illicit | Green: Licit | Gray: Unknown',
        font=dict(size=13)
    ),
    showlegend=True,
    xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
    yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
    height=620,
    paper_bgcolor='#1a1a2e',
    plot_bgcolor='#1a1a2e',
    font=dict(color='white'),
    legend=dict(
        bgcolor='rgba(0,0,0,0.5)',
        font=dict(color='white')
    )
)

print("Network graph built")


# Building the Risk Ranking Table

top_20_all = centrality_df.nlargest(20, 'risk_score')

def make_table_trace(df, visible=True):
    """
    Helper function — creates one table trace from a DataFrame.
    visible=True means it shows by default.
    visible=False means it's hidden until a filter button reveals it.
    
    go.Table creates a formatted table in Plotly.
    header = the top row with column names
    cells = the data rows
    """
    return go.Table(
        header=dict(
            values=['Rank', 'Transaction ID', 'Class', 
                    'Risk Score', 'Betweenness', 'PageRank', 
                    'In-Degree', 'Out-Degree'],
            fill_color='#2c3e50',
            font=dict(color='white', size=11),
            align='left',
            height=32
        ),
        cells=dict(
            values=[
                list(range(1, len(df)+1)),
                df['txId'].tolist(),
                df['class'].tolist(),
                df['risk_score'].round(4).tolist(),
                df['betweenness'].round(6).tolist(),
                df['pagerank'].round(6).tolist(),
                df['in_degree'].tolist(),
                df['out_degree'].tolist()
            ],
            # Colour each row based on class
            fill_color=[[
                '#fadbd8' if c == 'illicit' 
                else '#d5f5e3' if c == 'licit' 
                else '#f2f3f4' 
                for c in df['class']
            ]],
            align='left',
            height=28
        ),
        visible=visible
    )

# Create four versions of the table

table_all     = make_table_trace(centrality_df.nlargest(20, 'risk_score'), visible=True)
table_illicit = make_table_trace(
    centrality_df[centrality_df['class']=='illicit'].nlargest(20,'risk_score'), 
    visible=False
)
table_licit   = make_table_trace(
    centrality_df[centrality_df['class']=='licit'].nlargest(20,'risk_score'), 
    visible=False
)
table_unknown = make_table_trace(
    centrality_df[centrality_df['class']=='unknown'].nlargest(20,'risk_score'), 
    visible=False
)

table_fig = go.Figure(data=[table_all, table_illicit, table_licit, table_unknown])
table_fig.update_layout(
    title='Top 20 Nodes by Composite Risk Score',
    height=680,
    paper_bgcolor='#16213e',
    font=dict(color='white')
)

print("Risk table built")

# Building the Time Step Activity Chart


time_data = centrality_df.groupby(
    ['time_step', 'class']
).size().reset_index(name='count')

# One bar trace per class
time_illicit = time_data[time_data['class'] == 'illicit']
time_licit   = time_data[time_data['class'] == 'licit']
time_unknown = time_data[time_data['class'] == 'unknown']

time_fig = go.Figure()

time_fig.add_trace(go.Bar(
    x=time_illicit['time_step'],
    y=time_illicit['count'],
    name='Illicit',
    marker_color='#e74c3c',
    visible=True
))

time_fig.add_trace(go.Bar(
    x=time_licit['time_step'],
    y=time_licit['count'],
    name='Licit',
    marker_color='#2ecc71',
    visible=True
))

time_fig.add_trace(go.Bar(
    x=time_unknown['time_step'],
    y=time_unknown['count'],
    name='Unknown',
    marker_color='#95a5a6',
    visible=True
))

time_fig.update_layout(
    title='Transaction Activity by Time Step (Illicit Highlighted in Red)',
    xaxis_title='Time Step',
    yaxis_title='Number of Transactions',
    barmode='stack',
    height=450,
    paper_bgcolor='#1a1a2e',
    plot_bgcolor='#1a1a2e',
    font=dict(color='white'),
    legend=dict(bgcolor='rgba(0,0,0,0.5)')
)

print("Time chart built")

# Exporting the Dashboard to a Single HTML File


network_html = network_fig.to_html(
    full_html=False, 
    include_plotlyjs='cdn',
    div_id='network-chart'
)

table_html = table_fig.to_html(
    full_html=False, 
    include_plotlyjs=False,
    div_id='table-chart'
)

time_html = time_fig.to_html(
    full_html=False, 
    include_plotlyjs=False,
    div_id='time-chart'
)


filter_script = """
<script>
function filterByClass(selectedClass) {
    // Update the dropdown button label
    document.getElementById('filterLabel').innerText = 
        selectedClass === 'all' ? 'All Classes' :
        selectedClass.charAt(0).toUpperCase() + selectedClass.slice(1) + ' Only';

    // --- NETWORK GRAPH FILTER ---
    // Traces: 0=edges, 1=illicit nodes, 2=licit nodes, 3=unknown nodes, 4=top10
    var networkVisibility;
    if (selectedClass === 'all') {
        networkVisibility = [true, true, true, true, true, true];
    } else if (selectedClass === 'illicit') {
        networkVisibility = [true, true, false, false, false, true];
    } else if (selectedClass === 'licit') {
        networkVisibility = [true, false, true, false, false, true];
    } else {
        networkVisibility = [true, false, false, true, false, true];
    }
    Plotly.restyle('network-chart', {visible: networkVisibility});

    // --- TIME CHART FILTER ---
    // Traces: 0=illicit, 1=licit, 2=unknown
    var timeVisibility;
    if (selectedClass === 'all') {
        timeVisibility = [true, true, true];
    } else if (selectedClass === 'illicit') {
        timeVisibility = [true, false, false];
    } else if (selectedClass === 'licit') {
        timeVisibility = [false, true, false];
    } else {  // unknown
        timeVisibility = [false, false, true];
    }
    Plotly.restyle('time-chart', {visible: timeVisibility});

    // --- RISK TABLE FILTER ---
    // Traces: 0=all, 1=illicit, 2=licit, 3=unknown
    var tableVisibility;
    if (selectedClass === 'all') {
        tableVisibility = [true, false, false, false];
    } else if (selectedClass === 'illicit') {
        tableVisibility = [false, true, false, false];
    } else if (selectedClass === 'licit') {
        tableVisibility = [false, false, true, false];
    } else {  // unknown
        tableVisibility = [false, false, false, true];
    }
    Plotly.restyle('table-chart', {visible: tableVisibility});
}
</script>
"""

# The full HTML page
full_dashboard = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Blockchain Fraud Network Dashboard — Stage 7</title>
    <style>
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        
        body {{
            font-family: 'Segoe UI', Arial, sans-serif;
            background: #0f0f23;
            color: #ecf0f1;
            padding: 20px;
        }}
        
        .header {{
            text-align: center;
            padding: 30px 20px 20px;
            background: linear-gradient(135deg, #1a1a2e, #16213e);
            border-radius: 12px;
            margin-bottom: 25px;
            border: 1px solid #2c3e50;
        }}
        
        .header h1 {{ 
            color: #f39c12; 
            font-size: 26px; 
            margin-bottom: 8px; 
        }}
        
        .header p {{ 
            color: #95a5a6; 
            font-size: 13px; 
        }}
        
        .legend {{
            display: flex;
            justify-content: center;
            gap: 25px;
            flex-wrap: wrap;
            margin: 15px 0;
        }}
        
        .legend-item {{
            display: flex;
            align-items: center;
            gap: 8px;
            font-size: 13px;
        }}
        
        .legend-dot {{
            width: 14px;
            height: 14px;
            border-radius: 50%;
            display: inline-block;
        }}
        
        .filter-bar {{
            text-align: center;
            margin: 20px 0;
            padding: 15px;
            background: #16213e;
            border-radius: 10px;
            border: 1px solid #2c3e50;
        }}
        
        .filter-bar label {{
            font-size: 15px;
            font-weight: bold;
            color: #f39c12;
            margin-right: 15px;
        }}
        
        .filter-btn {{
            padding: 9px 20px;
            margin: 4px;
            border: 2px solid #2c3e50;
            background: #1a1a2e;
            color: #ecf0f1;
            border-radius: 6px;
            cursor: pointer;
            font-size: 13px;
            transition: all 0.2s;
        }}
        
        .filter-btn:hover {{
            background: #f39c12;
            color: #1a1a2e;
            border-color: #f39c12;
            font-weight: bold;
        }}
        
        .section {{
            background: #16213e;
            border-radius: 12px;
            padding: 20px;
            margin: 20px 0;
            border: 1px solid #2c3e50;
        }}
        
        .section h2 {{
            color: #f39c12;
            font-size: 17px;
            margin-bottom: 15px;
            padding-bottom: 10px;
            border-bottom: 1px solid #2c3e50;
        }}
        
        .footer {{
            text-align: center;
            color: #7f8c8d;
            font-size: 12px;
            margin-top: 30px;
            padding: 15px;
        }}
    </style>
</head>
<body>

<div class="header">
    <h1>Blockchain Fraud Network Dashboard</h1>
    <p>Stage 7 Analysis — Elliptic Bitcoin Transaction Dataset</p>
    <p>HNG Internship | Data Analytics Track</p>
    
    <div class="legend">
        <div class="legend-item">
            <span class="legend-dot" style="background:#f39c12;"></span>
            Top 10 Riskiest Nodes
        </div>
        <div class="legend-item">
            <span class="legend-dot" style="background:#e74c3c;"></span>
            Illicit (Confirmed Fraud)
        </div>
        <div class="legend-item">
            <span class="legend-dot" style="background:#2ecc71;"></span>
            Licit (Confirmed Legitimate)
        </div>
        <div class="legend-item">
            <span class="legend-dot" style="background:#95a5a6;"></span>
            Unknown (Unlabelled)
        </div>
    </div>
</div>

<div class="filter-bar">
    <label>Filter All Charts By Class:</label>
    <button class="filter-btn" onclick="filterByClass('all')">All Classes</button>
    <button class="filter-btn" onclick="filterByClass('illicit')">Illicit Only</button>
    <button class="filter-btn" onclick="filterByClass('licit')">Licit Only</button>
    <button class="filter-btn" onclick="filterByClass('unknown')">Unknown Only</button>
</div>

<div class="section">
    <h2>Transaction Network Graph</h2>
    {network_html}
</div>

<div class="section">
    <h2>Top 20 Highest-Risk Nodes — Composite Risk Ranking</h2>
    {table_html}
</div>

<div class="section">
    <h2>Transaction Activity Over Time</h2>
    {time_html}
</div>

{filter_script}

<div class="footer">
    <p>Dashboard built with Python & Plotly | Data: Elliptic Bitcoin Transaction Dataset</p>
    <p>Risk Score = (Betweenness × 0.4) + (PageRank × 0.3) + 
       (In-Degree × 0.15) + (Out-Degree × 0.15)</p>
</div>

</body>
</html>"""

# Write everything to a single file

with open('dashboard.html', 'w', encoding='utf-8') as f:
    f.write(full_dashboard)

print("dashboard.html saved successfully!")
print()
print("Find it in your project folder.")
print("Double-click it to open in Chrome or Edge.")
print("The filter buttons will update ALL three charts simultaneously.")