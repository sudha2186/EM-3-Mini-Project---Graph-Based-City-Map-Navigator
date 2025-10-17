import tkinter as tk
from tkinter import ttk, messagebox
import networkx as nx
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import pandas as pd
from matplotlib.patches import FancyBboxPatch

# --------------------------------
# 1. Build a richer weighted graph
# --------------------------------
G = nx.Graph()
G.add_weighted_edges_from([
    ("Mumbai", "Pune", 150),
    ("Mumbai", "Nashik", 170),
    ("Mumbai", "Goa", 590),
    ("Pune", "Nagpur", 700),
    ("Pune", "Bengaluru", 840),
    ("Nashik", "Nagpur", 650),
    ("Pune", "Surat", 320),
    ("Surat", "Ahmedabad", 265),
    ("Ahmedabad", "Vadodara", 110),
    ("Vadodara", "Surat", 160),
    ("Nashik", "Ahmedabad", 480),
    ("Nagpur", "Ahmedabad", 890),
    ("Ahmedabad", "Indore", 360),
    ("Indore", "Bhopal", 190),
    ("Bhopal", "Nagpur", 350),
    ("Goa", "Bengaluru", 560),
    ("Bengaluru", "Nagpur", 1200),
    ("Indore", "Mumbai", 780),
    ("Vadodara", "Indore", 470)
])

cities = sorted(list(G.nodes()))
AVG_SPEED = 60  # km/h

# --------------------------------
# 2. Main Window
# --------------------------------
root = tk.Tk()
root.title("🗺️ City Map Navigator")
root.geometry("620x500")
root.configure(bg="#f8f9fa")

tk.Label(root, text="Graph-Based City Map Navigator",
         font=("Helvetica", 18, "bold"), bg="#f8f9fa", fg="#0d6efd").pack(pady=18)

frame = tk.Frame(root, bg="#f8f9fa")
frame.pack(pady=8)

tk.Label(frame, text="Source City:", font=("Arial", 11, "bold"),
         bg="#f8f9fa").grid(row=0, column=0, padx=10, pady=8, sticky="e")
src_var = tk.StringVar()
ttk.Combobox(frame, textvariable=src_var, values=cities,
             state="readonly", width=30).grid(row=0, column=1)

tk.Label(frame, text="Destination City:", font=("Arial", 11, "bold"),
         bg="#f8f9fa").grid(row=1, column=0, padx=10, pady=8, sticky="e")
dest_var = tk.StringVar()
ttk.Combobox(frame, textvariable=dest_var, values=cities,
             state="readonly", width=30).grid(row=1, column=1)

tk.Label(frame, text="Via (Optional):", font=("Arial", 11, "bold"),
         bg="#f8f9fa").grid(row=2, column=0, padx=10, pady=8, sticky="e")
via_var = tk.StringVar()
ttk.Combobox(frame, textvariable=via_var,
             values=["None"] + cities, state="readonly", width=30).grid(row=2, column=1)
via_var.set("None")

# --------------------------------
# 3. Route Summary Page (Improved)
# --------------------------------
def open_result_window(path, distance, time_text):
    result_window = tk.Toplevel(root)
    result_window.title("🚗 Route Summary")
    result_window.geometry("1200x850")
    result_window.configure(bg="#f9fafc")

    header = tk.Frame(result_window, bg="#ffffff", relief="solid", bd=1)
    header.pack(pady=15, padx=20, fill="x")
    tk.Label(header, text="🗺️ Route Summary",
             font=("Helvetica", 20, "bold"), fg="#0d6efd", bg="#ffffff").pack(pady=10)

    info_frame = tk.Frame(result_window, bg="#ffffff", relief="groove", bd=2)
    info_frame.pack(pady=10, padx=25, fill="x")
    tk.Label(info_frame, text="Shortest Route:", font=("Arial", 12, "bold"),
             fg="#198754", bg="#ffffff").pack(pady=(10, 2))
    tk.Label(info_frame, text=" → ".join(path), font=("Arial", 12),
             fg="#000", bg="#ffffff", wraplength=700).pack()
    tk.Label(info_frame, text=f"\nTotal Distance: {distance} km",
             font=("Arial", 11), bg="#ffffff").pack()
    tk.Label(info_frame, text=f"Estimated Travel Time: {time_text}",
             font=("Arial", 11), bg="#ffffff").pack(pady=(0, 10))

    # ---------------- Graph Drawing ----------------
    pos = nx.spring_layout(G, seed=42, k=0.7)
    fig, ax = plt.subplots(figsize=(10, 7))
    fig.patch.set_facecolor("#f9fafc")
    ax.set_facecolor("#eef2f3")
    ax.axis("off")

    # Draw edges first
    nx.draw_networkx_edges(G, pos, width=1.3, edge_color="#777", ax=ax)
    nx.draw_networkx_edge_labels(G, pos, edge_labels=nx.get_edge_attributes(G, "weight"),
                                 font_size=8, ax=ax)
    nx.draw_networkx_edges(G, pos, edgelist=list(zip(path, path[1:])),
                           edge_color="#e53935", width=3.5, ax=ax)

    # Draw nodes as rounded rectangles with text inside
    for node, (x, y) in pos.items():
        width, height = 0.18, 0.08
        rect = FancyBboxPatch((x - width / 2, y - height / 2),
                              width, height,
                              boxstyle="round,pad=0.02,rounding_size=0.03",
                              linewidth=1.5, facecolor="#90caf9",
                              edgecolor="#1565c0")
        ax.add_patch(rect)
        ax.text(x, y, node, ha="center", va="center", fontsize=9, fontweight="bold")

    ax.set_title(f"{' → '.join(path)} ({distance} km)", fontsize=12, pad=12, color="#333")

    canvas = FigureCanvasTkAgg(fig, master=result_window)
    canvas.draw()
    canvas.get_tk_widget().pack(fill="both", expand=True, pady=5)
    plt.close(fig)

    tk.Label(result_window, text="🟦 City  🔴 Route  ⚫ Road",
             font=("Arial", 10), bg="#f9fafc", fg="#555").pack()

    tk.Button(result_window, text="← Back", command=result_window.destroy,
              font=("Arial", 11, "bold"), bg="#0d6efd", fg="white",
              padx=12, pady=6).pack(pady=15)

# --------------------------------
# 4. Route Finding Logic
# --------------------------------
def find_route():
    src, dest, via = src_var.get(), dest_var.get(), via_var.get()

    if not src or not dest:
        messagebox.showwarning("Input Error", "Please select both source and destination.")
        return
    if src == dest:
        messagebox.showinfo("Invalid", "Source and destination cannot be the same.")
        return

    try:
        if via == "None" or via == "" or via in (src, dest):
            if not nx.has_path(G, src, dest):
                messagebox.showerror("No Path", f"No path between {src} and {dest}.")
                return
            path = nx.shortest_path(G, src, dest, weight="weight")
            distance = nx.shortest_path_length(G, src, dest, weight="weight")
        else:
            if not nx.has_path(G, src, via):
                messagebox.showwarning("No Connection", f"No path between {src} and {via}. Using direct route.")
                if not nx.has_path(G, src, dest):
                    messagebox.showerror("No Path", f"No path between {src} and {dest}.")
                    return
                path = nx.shortest_path(G, src, dest, weight="weight")
                distance = nx.shortest_path_length(G, src, dest, weight="weight")
            elif not nx.has_path(G, via, dest):
                messagebox.showwarning("No Connection", f"No path between {via} and {dest}. Using direct route.")
                if not nx.has_path(G, src, dest):
                    messagebox.showerror("No Path", f"No path between {src} and {dest}.")
                    return
                path = nx.shortest_path(G, src, dest, weight="weight")
                distance = nx.shortest_path_length(G, src, dest, weight="weight")
            else:
                path1 = nx.shortest_path(G, src, via, weight="weight")
                path2 = nx.shortest_path(G, via, dest, weight="weight")[1:]
                path = path1 + path2
                distance = nx.shortest_path_length(G, src, via, weight="weight") + \
                           nx.shortest_path_length(G, via, dest, weight="weight")

        time_hr = distance / AVG_SPEED
        hrs, mins = divmod(time_hr * 60, 60)
        time_text = f"{int(hrs)}h {int(mins)}m"

        open_result_window(path, distance, time_text)

    except nx.NetworkXNoPath:
        messagebox.showerror("No Path", "No route found between the selected cities.")

# --------------------------------
# 5. Advanced Maths Section
# --------------------------------
def show_adjacency_table():
    matrix = nx.to_pandas_adjacency(G, weight="weight").astype(int)
    win = tk.Toplevel(root)
    win.title("Adjacency Matrix")
    win.geometry("950x500")
    win.configure(bg="#ffffff")
    tk.Label(win, text="Adjacency Matrix (0 means no direct edge)",
             font=("Helvetica", 14, "bold"), fg="#0d6efd", bg="#ffffff").pack(pady=10)

    table = ttk.Treeview(win, columns=["City"] + list(matrix.columns), show="headings")
    for col in ["City"] + list(matrix.columns):
        table.heading(col, text=col)
        table.column(col, width=80, anchor="center")
    for idx, row in matrix.iterrows():
        table.insert("", "end", values=[idx] + list(row))
    table.pack(fill="both", expand=True, padx=10, pady=10)

def show_incidence_matrix_view():
    # Pure NetworkX + Pandas (no SciPy needed)
    edges = list(G.edges())
    nodes = list(G.nodes())
    inc = pd.DataFrame(0, index=nodes, columns=[f"e{i+1}" for i in range(len(edges))])
    for i, (u, v) in enumerate(edges):
        inc.loc[u, f"e{i+1}"] = 1
        inc.loc[v, f"e{i+1}"] = 1

    win = tk.Toplevel(root)
    win.title("Incidence Matrix")
    win.geometry("950x500")
    win.configure(bg="#ffffff")
    tk.Label(win, text="Incidence Matrix (rows=cities, cols=edges)",
             font=("Helvetica", 14, "bold"), fg="#0d6efd", bg="#ffffff").pack(pady=10)

    table = ttk.Treeview(win, columns=["City"] + list(inc.columns), show="headings")
    for col in ["City"] + list(inc.columns):
        table.heading(col, text=col)
        table.column(col, width=60 if col != "City" else 150, anchor="center")
    for idx, row in inc.iterrows():
        table.insert("", "end", values=[idx] + list(row))
    table.pack(fill="both", expand=True, padx=10, pady=10)

def show_degree_list():
    deg = dict(G.degree())
    win = tk.Toplevel(root)
    win.title("Node Degrees")
    win.geometry("350x300")
    win.configure(bg="#ffffff")
    tk.Label(win, text="City Degrees", font=("Helvetica", 14, "bold"),
             fg="#0d6efd", bg="#ffffff").pack(pady=8)
    for city, d in deg.items():
        tk.Label(win, text=f"{city}: {d} connections",
                 font=("Arial", 11), bg="#ffffff").pack(anchor="w", padx=12)

# --------------------------------
# 6. Buttons
# --------------------------------
def show_math_menu():
    menu = tk.Toplevel(root)
    menu.title("Advanced Math Options")
    menu.geometry("360x240")
    menu.configure(bg="#ffffff")
    tk.Label(menu, text="Advanced Graph Details", font=("Helvetica", 14, "bold"),
             fg="#0d6efd", bg="#ffffff").pack(pady=10)
    tk.Button(menu, text="Adjacency Matrix (table)", command=show_adjacency_table,
              bg="#0d6efd", fg="white", width=25).pack(pady=6)
    tk.Button(menu, text="Incidence Matrix (table)", command=show_incidence_matrix_view,
              bg="#6610f2", fg="white", width=25).pack(pady=6)
    tk.Button(menu, text="City Degrees", command=show_degree_list,
              bg="#198754", fg="white", width=25).pack(pady=6)
    tk.Button(menu, text="Close", command=menu.destroy, bg="#dc3545", fg="white", width=25).pack(pady=8)

control = tk.Frame(root, bg="#f8f9fa")
control.pack(pady=12)
tk.Button(control, text="Find Route", command=find_route,
          font=("Arial", 12, "bold"), bg="#198754", fg="white",
          width=16).grid(row=0, column=0, padx=8)
tk.Button(control, text="🔍 Advanced (Math View)", command=show_math_menu,
          font=("Arial", 11, "bold"), bg="#0d6efd", fg="white",
          width=18).grid(row=0, column=1, padx=8)

root.mainloop()
