import numpy as np
import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt
from matplotlib.widgets import RadioButtons

# =========================
# 1. READ FULL CSV
# =========================
df = pd.read_csv("data/singapore_mrt_edges.csv")

# Add miles column from km
df["miles"] = (df["km"] * 0.621371).round(2)

# =========================
# 2. SELECT ONLY A SMALL SUBGRAPH
# =========================
selected_stations = {
    "Mattar",
    "MacPherson",
    "Ubi",
    "Kaki Bukit",
    "Tai Seng",
    "Paya Lebar",
    "Dakota",
    "Aljunied",
    "Eunos",
    "Kembangan"
}

df_small = df[
    df["station_a"].isin(selected_stations) &
    df["station_b"].isin(selected_stations)
].copy()

# =========================
# 3. CREATE GRAPH
# =========================
G = nx.Graph()

for _, row in df_small.iterrows():
    G.add_edge(
        row["station_a"],
        row["station_b"],
        line=row["line"],
        km=row["km"],
        miles=row["miles"]
    )

# =========================
# 5. LINE COLORS
# =========================
line_colors = {
    "East-West Line": "green",
    "Circle Line": "orange",
    "Downtown Line": "blue"
}

# =========================
# 6. MANUAL POSITIONS FOR SMALL FIGURE
# =========================
pos = {
    "Mattar": (0.74, 0.42),
    "MacPherson": (2.2, 1.2),
    "Ubi": (3.72, 2.19),
    "Kaki Bukit": (5.17, 3.10),

    "Tai Seng": (0.8, 3.0),
    "Paya Lebar": (3.38, -1.44),
    "Dakota": (3.39, -5.24),

    "Aljunied": (1.87, -2.47),
    "Eunos": (4.78, -0.48),
    "Kembangan": (6.15, 0.40)
}

# =========================
# 7. DETECT INTERCHANGES
# =========================
line_stations = {}

for u, v, data in G.edges(data=True):
    line = data["line"]

    if u not in line_stations:
        line_stations[u] = set()
    if v not in line_stations:
        line_stations[v] = set()

    line_stations[u].add(line)
    line_stations[v].add(line)

interchanges = {
    station for station, lines in line_stations.items() 
    if len(lines) > 1
}

# =========================
# 8. NODE SIZES
# =========================
node_sizes = []
for node in G.nodes():
    if node in interchanges:
        node_sizes.append(520)
    else:
        node_sizes.append(430)

# =========================
# 9. NODE COLORS
# =========================
node_colors = []
for node in G.nodes():
    if node in interchanges:
        node_colors.append("#d9d9d9")
    else:
        single_line = list(line_stations[node])[0]
        node_colors.append(line_colors[single_line])

# =========================
# 10. LABEL POSITIONS
# =========================
label_pos = {}

for node in G.nodes():
    x, y = pos[node]
    label_pos[node] = (x + 0.20, y + 0.10)

# # Manual overrides for cleaner layout
label_pos["Mattar"] = (0.87, 0.01)
label_pos["MacPherson"] = (2.45, 1.01)
label_pos["Ubi"] = (3.73, 2.57)
label_pos["Kaki Bukit"] = (5.10, 2.60)

label_pos["Tai Seng"] = (0.93, 3.27)
label_pos["Paya Lebar"] = (3.54, -1.8)
label_pos["Dakota"] = (3.49, -5.57)

label_pos["Aljunied"] = (1.96, -2.85)
label_pos["Eunos"] = (4.87, -0.91)
label_pos["Kembangan"] = (5.92, 0.94)

# =========================
# 11. CREATE FIGURE + RADIO + STATS BOX
# =========================
fig, ax = plt.subplots(figsize=(13, 9), facecolor="#f2f2f2")
ax.set_facecolor("#f2f2f2")
plt.subplots_adjust(left=0.12, right=0.95, top=0.90, bottom=0.05)

# Radio button area
ax_radio = fig.add_axes([0.04, 0.72, 0.10, 0.10])
radio = RadioButtons(ax_radio, ("km", "miles"))
ax_radio.set_title("Select unit", fontsize=10)

# =========================
# 13. DRAW FUNCTION
# =========================
def draw_graph(unit):
    ax.clear()
    ax.set_facecolor("#f2f2f2")

    # Build edge labels based on selected unit
    edge_labels = {}
    for u, v, data in G.edges(data=True):
        if unit == "km":
            edge_labels[(u, v)] = f"{data['km']:.2f} km"
        else:
            edge_labels[(u, v)] = f"{data['miles']:.2f} mi"

    # Draw edges one by one with line color
    for u, v, data in G.edges(data=True):
        nx.draw_networkx_edges(
            G,
            pos,
            edgelist=[(u, v)],
            edge_color=line_colors[data["line"]],
            width=3,
            ax=ax
        )

    # Draw nodes
    nx.draw_networkx_nodes(
        G,
        pos,
        node_size=node_sizes,
        node_color=node_colors,
        edgecolors="none",
        ax=ax
    )

    # Draw station labels using adjusted label_pos
    nx.draw_networkx_labels(
        G,
        label_pos,
        font_size=10,
        font_color="#333333",
        font_weight="bold",
        horizontalalignment="left",
        verticalalignment="center",
        ax=ax
    )

    # Draw edge labels
    nx.draw_networkx_edge_labels(
        G,
        pos,
        edge_labels=edge_labels,
        font_size=8,
        rotate=True,
        bbox=dict(
            facecolor="white",
            edgecolor="none",
            alpha=1,
            pad=0.15
        ),
        ax=ax
    )

    # Legend
    legend_handles = []
    for line_name, color in line_colors.items():
        handle, = ax.plot([], [], color=color, linewidth=3, label=line_name)
        legend_handles.append(handle)

    interchange_handle, = ax.plot(
        [], [],
        marker="o",
        markersize=9,
        color="#d9d9d9",
        linestyle="None",
        label="Interchange Station"
    )
    legend_handles.append(interchange_handle)

    ax.legend(
        handles=legend_handles,
        loc="lower right",
        fontsize=8,
        frameon=True,
        title="Key"
    )

    ax.set_title("Sample Chart", fontsize=14, pad=10)
    ax.axis("off")

# =========================
# 14. RADIO CALLBACK
# =========================
def on_click(label):
    draw_graph(label)
    fig.canvas.draw_idle()

radio.on_clicked(on_click)

# =========================
# 15. INITIAL DRAW
# =========================
draw_graph("km")

plt.savefig("output/sample_chart.png", dpi=300, bbox_inches="tight")
plt.show()