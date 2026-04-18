import numpy as np
import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt

from matplotlib.widgets import RadioButtons

# =========================
# 1. READ DATA
# =========================
# Read MRT edge data from CSV
df = pd.read_csv('data/singapore_mrt_edges.csv')

# Add a miles column converted from km
df['miles'] = (df['km'] * 0.621371).round(2)

# ==============================
# 2. BUILD THE NETWORKX GRAPH
# ==============================
# Create an undirected graph
G = nx.Graph()

# Add one edge per CSV row with line and distance attributes
for _, row in df.iterrows():
    G.add_edge(
        row['station_a'],
        row['station_b'],
        line=row['line'],
        km=row['km'],
        miles=row['miles']
    )

# =======================
# 3. COMPUTE NETWORK STATISTICS (TASK 2)
# =======================
# Extract all graph edges
edges = list(G.edges(data=True))
num_edges = len(edges)

# Create NumPy arrays for distance values
km_values = np.array([data['km'] for _, _, data in edges])
mile_values = np.array([data['miles'] for _, _, data in edges])

# Total network length
total_km = np.sum(km_values)
total_miles = np.sum(mile_values)

# Average edge distance
average_km = np.mean(km_values)
average_miles = np.mean(mile_values) 

# =========================
# 4. DEFINE LINE COLORS
# =========================
# Fixed color scheme for each MRT line
line_colors = {
    'East-West Line': 'green',
    'North-South Line': 'red',
    'North East Line': 'purple',
    'Circle Line': 'orange',
    'Downtown Line': 'blue'
}

# =======================
# 5. TRACK WHICH LINES EACH STATION BELONGS TO
# =======================
station_lines = {}

# Build station -> set(lines) mapping
for u, v, data in G.edges(data=True):
    line = data['line']

    if u not in station_lines:
        station_lines[u] = set()
    if v not in station_lines:
        station_lines[v] = set()

    station_lines[u].add(line)
    station_lines[v].add(line)

# Stations that belong to more than one line
interchanges = {
    station for station, lines in station_lines.items() 
    if len(lines) > 1
}
    
# =========================
# 6. FIND INTERCHANGE STATIONS BETWEEN TWO LINES
# =========================
def find_interchange_station(station_lines, line1, line2):
    """
    Return stations shared by both given lines.
    """
    return [
        station
        for station, lines in station_lines.items()
        if line1 in lines and line2 in lines
    ]

# ========================
# 7. GET ORDERED STATIONS AND DISTANCES
# FROM THE CSV FILE
# =======================
def get_line_sequence(df, line_name):
    """
    Return:
    - stations: stations in CSV order for one line
    - distances: distances between consecutive stations
    """
    line_df = df[df['line'] == line_name].reset_index(drop=True)

    # Raise an error if the line does not exist
    if line_df.empty:
        raise ValueError(f"Not found: {line_name}")

    # First station comes from the first station_a
    # Remaining stations come from station_b
    stations = [line_df.iloc[0]['station_a']] + line_df['station_b'].tolist()

    # Distances between consecutive stations
    distances = line_df['km'].tolist()

    return stations, distances

# =========================
# 8. CALCULATE POSITIONS FOR A VERTICAL LINE
# =========================
def calculate_vertical_positions(stations, distances, scale_factor=30):
    """
    Draw a vertical line:
    - x stays fixed
    - y decreases according to distance * scale
    """
    pos = {}
    y_position = 0

    # First station starts at the origin
    pos[stations[0]] = (0, y_position)

    # Compute the remaining station positions
    for i in range(1, len(stations)):
        y_position -=distances[i-1] *scale_factor
        pos[stations[i]] = (0, y_position)

    return pos

# =========================
# 9. CALCULATE POSITIONS FOR A DIAGONAL LINE
# =========================
def calculate_diagonal_positions(stations, distances, base_station, center, angle_degrees=45, scale_factor=30):
    """
    Draw a diagonal line using:
    - base_station: the station connected to Circle Line
    - center: coordinates of the base station
    - angle_degrees: diagonal angle
    - scale_factor: distance scaling factor
    """
    pos = {}

    # Locate the base station inside the ordered station list
    base_idx = stations.index(base_station)
    pos[base_station] = center

    # Forward and backward directions
    theta_up = np.radians(angle_degrees)
    theta_down = theta_up + np.pi   

    # Draw stations after the base station
    x, y = center
    for i in range(base_idx + 1, len(stations)):
        d = distances[i - 1] * scale_factor
        x = x + d * np.cos(theta_up)
        y = y + d * np.sin(theta_up)
        pos[stations[i]] = (x, y)

    # Draw stations before the base station
    x, y = center
    for i in range(base_idx - 1, -1, -1):
        d = distances[i] * scale_factor
        x = x + d * np.cos(theta_down)
        y = y + d * np.sin(theta_down)
        pos[stations[i]] = (x, y)

    return pos

# =========================
# 10. EXTRACT LINE SEQUENCES
# =========================
ns_stations, ns_distances = get_line_sequence(df, 'North-South Line')
ew_stations, ew_distances = get_line_sequence(df, 'East-West Line')
dt_stations, dt_distances = get_line_sequence(df, 'Downtown Line')
ne_stations, ne_distances = get_line_sequence(df, 'North East Line')

# =========================
# 11. CALCULATE NORTH-SOUTH LINE POSITIONS
# =========================
ns_position = calculate_vertical_positions(ns_stations, ns_distances, scale_factor=30)

# =========================
# 12. MANUAL POSITIONS FOR CIRCLE LINE
# =========================
circle_positions = {
    'Lorong Chuan': (39.6, -85.8),
    'Serangoon': (67.5, -76.8),
    'Bartley': (108.8, -75.8),
    'Tai Seng': (148.5, -80.8),
    'MacPherson': (181.1, -90.0),
    'Paya Lebar': (208.5, -104.8),
    'Dakota': (237.8, -130.0),
}

# =========================
# 13. FIND BASE STATIONS FOR DIAGONAL LINES
# =========================
ew_base = find_interchange_station(station_lines, 'Circle Line', 'East-West Line')[0]
dt_base = find_interchange_station(station_lines, 'Circle Line', 'Downtown Line')[0]
ne_base = find_interchange_station(station_lines, 'Circle Line', 'North East Line')[0]

# =========================
# 14. CALCULATE DIAGONAL LINE POSITIONS
# =========================
ew_position = calculate_diagonal_positions(
    ew_stations, ew_distances, ew_base, circle_positions[ew_base],
    angle_degrees=45, scale_factor=30
)

dt_position = calculate_diagonal_positions(
    dt_stations, dt_distances, dt_base, circle_positions[dt_base],
    angle_degrees=45, scale_factor=30
)

ne_position = calculate_diagonal_positions(
    ne_stations, ne_distances, ne_base, circle_positions[ne_base],
    angle_degrees=45, scale_factor=30
)

# =========================
# 15. MERGE ALL POSITIONS INTO ONE DICTIONARY
# =========================
pos = {}
pos.update(ns_position)
pos.update(circle_positions)
pos.update(ew_position)
pos.update(dt_position)
pos.update(ne_position)

# =========================
# 16. DEFINE STATION LABEL POSITIONS
# =========================
label_pos = {}

# Labels for North-South Line
for node in ns_stations:
    x, y = (pos[node])
    label_pos[node] = (x + 5.00, y - 6.00)

# Labels for North East Line
for node in ne_stations:
    x, y = pos[node]
    label_pos[node] = (x + 2.00, y - 7.20)

# Labels for East-West Line
for node in ew_stations:
    x, y = pos[node]
    label_pos[node] = (x + 2.10, y - 7.20)

# Labels for Downtown Line
for node in dt_stations:
    x, y = pos[node]
    label_pos[node] = (x - 36.5, y - 1.0)

# Labels for Circle Line
for node in circle_positions:
    x, y = pos[node]
    label_pos[node] = (x -6.50, y + 9.50)

# Manual label adjustments for crowded stations
label_pos['Serangoon'] = (69.5, -87.0)
label_pos['MacPherson'] = (188.4, -88.7)
label_pos['Paya Lebar'] = (217.4, -107.1)
label_pos['Lorong Chuan'] = (19.9, -74.3)
label_pos['Dakota'] = (237.6, -138.5)
label_pos['Ubi'] = (189.7,-64.8)
label_pos['Mattar'] = (142.0,-109.0)
label_pos['Kaki Bukit'] = (199.0,-40.3)

# =========================
# 17. DEFINE NODE SIZES
# =========================
node_sizes = []

# Interchange stations are larger
for node in G.nodes():
    if node in interchanges:
        node_sizes.append(400)
    else:
        node_sizes.append(300)

# =========================
# 18. DEFINE NODE COLORS
# =========================
node_colors = []

# Interchanges are grey, normal stations use line colors
for node in G.nodes():
    if node in interchanges:
        node_colors.append('#d9d9d9')  
    else:
        single_line = list(station_lines[node])[0]
        node_colors.append(line_colors[single_line])
# =========================
# 19. EDGE LABELS
# =========================
def get_edge_labels(G, unit):
    """
    Build edge labels for km or miles.
    """
    edge_labels = {}
    for u, v, data in G.edges(data=True):
        if unit == "km":
            edge_labels[(u, v)] = f"{data['km']:.2f}"
        else:
            edge_labels[(u, v)] = f"{data['miles']:.2f}"
    return edge_labels

# =========================
# 20. CREATE FIGURE, RADIO BUTTONS, AND STATS BOX
# =========================
fig, ax = plt.subplots(figsize=(18, 16), facecolor="#f2f2f2")

# Keep x and y scales equal
ax.set_aspect('equal', adjustable='box')

# Leave room for radio buttons, legend, and stats box
plt.subplots_adjust(left=0.03, right=0.99, top=0.94, bottom=0.06)

# Radio buttons for switching units
ax_radio = fig.add_axes([0.02, 0.75, 0.10, 0.10])
radio = RadioButtons(ax_radio, ('km', 'miles'))
ax_radio.set_title("Select unit", fontsize=10)

# Stats box for Task 2 output
ax_stats = fig.add_axes([0.70, 0.08, 0.20, 0.16])

def update_stats_box(unit):
    """
    Update the statistics box for the selected unit.
    """
    ax_stats.clear()

    ax_stats.set_facecolor('#f7fbff')
    ax_stats.set_xticks([])
    ax_stats.set_yticks([])

    # Draw visible border around the stats box
    for spine in ax_stats.spines.values():
        spine.set_visible(True)
        spine.set_linewidth(0.8)
        spine.set_edgecolor('#c9d8e6')

    ax_stats.set_title(
        "Network Statistics",
        fontsize=9.5,
        pad=8,
        color='#5b6f82',
        fontweight='bold'
    )

    # Pick values based on selected unit
    if unit == 'km':
        total_value = f"{total_km:.2f} km"
        avg_value = f"{average_km:.2f} km"
    else:
        total_value = f"{total_miles:.2f} mi"
        avg_value = f"{average_miles:.2f} mi"

    label_color = '#6b7280'
    value_color = '#4b5563'
    note_color = '#94a3b8'

    # Number of edges
    ax_stats.text(
        0.07, 0.74, "Number of edges",
        transform=ax_stats.transAxes,
        fontsize=8,
        color=label_color,
        fontweight='bold',
        va='center',
        ha='left'
    )
    ax_stats.text(
        0.93, 0.74, f"{num_edges}",
        transform=ax_stats.transAxes,
        fontsize=10,
        color=value_color,
        va='center',
        ha='right'
    )

    # Total network length
    ax_stats.text(
        0.07, 0.50, "Total network length",
        transform=ax_stats.transAxes,
        fontsize=8,
        color=label_color,
        fontweight='bold',
        va='center',
        ha='left'
    )
    ax_stats.text(
        0.93, 0.50, total_value,
        transform=ax_stats.transAxes,
        fontsize=10,
        color=value_color,
        va='center',
        ha='right'
    )

    # Average edge distance
    ax_stats.text(
        0.07, 0.26, "Average edge distance",
        transform=ax_stats.transAxes,
        fontsize=8,
        color=label_color,
        fontweight='bold',
        va='center',
        ha='left'
    )
    ax_stats.text(
        0.93, 0.26, avg_value,
        transform=ax_stats.transAxes,
        fontsize=10,
        color=value_color,
        va='center',
        ha='right'
    )

    # Footer note for the displayed unit
    ax_stats.text(
        0.07, 0.08, f"Displayed unit: {unit}",
        transform=ax_stats.transAxes,
        fontsize=7.5,
        color=note_color,
        style='italic',
        va='center',
        ha='left'
    )

    # Divider lines
    ax_stats.plot([0.06, 0.94], [0.62, 0.62], transform=ax_stats.transAxes, color='#e2e8f0', linewidth=1)
    ax_stats.plot([0.06, 0.94], [0.38, 0.38], transform=ax_stats.transAxes, color='#e2e8f0', linewidth=1)

# =========================
# 21. MAIN DRAW FUNCTION
# =========================
def draw_graph(unit):
    """
    Draw the MRT network using either km or miles labels.
    """
    ax.clear() 

    # defind edge labels for the selected unit
    edge_labels = get_edge_labels(G, unit) 

    # Draw all colored edges
    for u, v, data in G.edges(data=True):
        nx.draw_networkx_edges( 
            G,
            pos, 
            edgelist=[(u, v)], 
            width=3, 
            edge_color=line_colors[data['line']],
            ax=ax ) 

    # Draw all station nodes
    nx.draw_networkx_nodes(
        G, 
        pos, 
        node_size=node_sizes, 
        node_color=node_colors, 
        edgecolors='none', 
        linewidths=0, 
        ax=ax 
    ) 

    # Draw station names
    nx.draw_networkx_labels( 
        G, 
        label_pos, 
        font_size=8.0, 
        font_color='#333333', 
        font_weight='bold', 
        horizontalalignment='left', 
        verticalalignment='center', 
        ax=ax 
    ) 

    # Draw edge distance labels
    nx.draw_networkx_edge_labels( 
        G, 
        pos, 
        edge_labels= edge_labels, 
        font_size=7, 
        rotate=True, 
        bbox=dict( 
            facecolor='white',
            edgecolor='none', 
            alpha=1, 
            pad=0.05), 

        ax=ax ) 

    # Build legend entries
    legend_handles = []
    for line_name, color in line_colors.items():
        handle, = ax.plot([], [], color=color, linewidth=3, label=line_name)
        legend_handles.append(handle)

    interchange_handle, = ax.plot(
        [], [],
        marker='o',
        markersize=10,
        color='#d9d9d9',
        linestyle='None',
        label='Interchange Station'
    )
    legend_handles.append(interchange_handle)

    ax.legend(
        handles=legend_handles,
        loc='upper right',
        bbox_to_anchor=(1.00, 1.00),
        fontsize=8,
        frameon=True,
        title='MRT Lines'
    )

    # Main chart title
    ax.set_title(f"Singapore MRT Network Section ({unit})", fontsize=14, pad=2)

    # Auto-compute display range from node coordinates
    xs = [p[0] for p in pos.values()]
    ys = [p[1] for p in pos.values()]

    ax.set_xlim(min(xs) - 20, max(xs) + 100)   # tăng mạnh bên phải
    ax.set_ylim(min(ys) - 25, max(ys) + 15)

    # Hide axes
    ax.axis('off')

    # Update statistics box 
    update_stats_box(unit)


# =========================
# 22. RADIO CALLBACK
# =========================
def on_click(label):
    """
    Redraw the chart when the user changes the unit.
    """
    draw_graph(label)
    fig.canvas.draw_idle()

radio.on_clicked(on_click)

# =========================
# 23. INITIAL DRAW + SAVE OUTPUT
# =========================
draw_graph('km')

# Save the initial map image
plt.savefig('output/task1_task2_map.png', dpi=300, bbox_inches='tight')

# Show the figure window
plt.show()