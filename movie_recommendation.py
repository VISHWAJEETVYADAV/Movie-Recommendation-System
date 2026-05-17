import tkinter as tk
from tkinter import ttk
import heapq
import csv
import networkx as nx
import matplotlib.pyplot as plt

# ==============================
# Movie Class
# ==============================
class Movie:
    def __init__(self, title, genre, rating, year):
        self.title = title
        self.genre = genre
        self.rating = rating
        self.year = year


# ==============================
# Load Dataset
# ==============================
def load_movies_from_csv(filename):
    movie_list = []

    with open(filename, newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)

        for row in reader:
            title = row.get('title') or "Unknown"
            genre = row.get('genre') or "Unknown"

            try:
                rating = float(row.get('rating') or 0)
            except:
                rating = 0

            try:
                year = int(row.get('year') or 0)
            except:
                year = 0

            movie_list.append(Movie(title, genre, rating, year))

    return movie_list


movies = load_movies_from_csv("movie_re.csv")
genre_list = ["All"] + sorted(set(m.genre for m in movies))


# ==============================
# Heuristic Function
# ==============================
def heuristic(movie, pref):
    score = 0

    if pref["genre"] != "All":
        if pref["genre"].lower() in movie.genre.lower():
            score += 5

    if pref["rating"] > 0:
        r_diff = abs(pref["rating"] - movie.rating)
        r_score = max(0, 10 - r_diff * 2)
        score += r_score

    if pref["year"] > 0:
        if movie.year >= pref["year"]:
            score += 3

    return score


# ==============================
# Best-First Search
# ==============================
def best_first_search(movie_list, pref, top_n=6):
    pq = []

    for i, movie in enumerate(movie_list):
        h = heuristic(movie, pref)
        heapq.heappush(pq, (-h, i, movie))

    results = []
    for _ in range(min(top_n, len(pq))):
        results.append(heapq.heappop(pq)[2])

    return results


# ==============================
# Recommend Movies
# ==============================
def recommend_movies():
    try:
        rating = float(rating_var.get()) if rating_var.get() else 0
        year = int(year_var.get()) if year_var.get() else 0
    except:
        rating = 0
        year = 0

    pref = {
        "genre": genre_var.get(),
        "rating": rating,
        "year": year
    }

    results = best_first_search(movies, pref)

    result_text.delete("1.0", tk.END)
    result_text.insert(tk.END, "🎬 Recommended Movies\n\n")

    for m in results:
        result_text.insert(tk.END,
            f"{m.title} ({m.year})\n"
            f"Genre: {m.genre}\n"
            f"Rating: ⭐ {m.rating}\n"
            "--------------------------------\n"
        )


# ==============================
# FLOW GRAPH WITH BFS NODE
# ==============================
def show_flow():
    try:
        rating = float(rating_var.get()) if rating_var.get() else 0
        year = int(year_var.get()) if year_var.get() else 0
    except:
        rating = 0
        year = 0

    pref = {
        "genre": genre_var.get(),
        "rating": rating,
        "year": year
    }

    G = nx.DiGraph()

    root = "User Preferences"
    bfs_node = "BFS Selection\n(Priority Queue)"
    result_node = "Recommended Movies"

    G.add_node(root)
    G.add_node(bfs_node)
    G.add_node(result_node)

    recommended = best_first_search(movies, pref, top_n=6)

    scores = []

    # Heuristic calculation nodes
    for movie in recommended:
        score = 0
        details = ""

        # Genre
        if pref["genre"] != "All":
            if pref["genre"].lower() in movie.genre.lower():
                score += 5
                details += "Genre: +5\n"
            else:
                details += "Genre: 0\n"
        else:
            details += "Genre: All\n"

        # Rating
        if pref["rating"] > 0:
            r_diff = abs(pref["rating"] - movie.rating)
            r_score = max(0, 10 - r_diff * 2)
            score += r_score
            details += f"Rating: +{round(r_score,1)}\n"

        # Year
        if pref["year"] > 0:
            if movie.year >= pref["year"]:
                score += 3
                details += "Year: +3\n"
            else:
                details += "Year: 0\n"

        label = f"{movie.title}\n{details}Total={round(score,1)}"

        scores.append((score, label))

        G.add_node(label)
        G.add_edge(root, label)

    # Connect movies → BFS
    for score, label in scores:
        G.add_edge(label, bfs_node)

    # BFS → Result
    G.add_edge(bfs_node, result_node)

    # Layout
    pos = {}
    pos[root] = (0, 3)

    spacing = len(scores)
    for i, (score, label) in enumerate(scores):
        pos[label] = (i - spacing/2, 1)

    pos[bfs_node] = (0, -0.5)
    pos[result_node] = (0, -2)

    # Colors
    colors = []
    for node in G.nodes():
        if node == root:
            colors.append("lightblue")
        elif node == bfs_node:
            colors.append("orange")
        elif node == result_node:
            colors.append("lightgreen")
        else:
            colors.append("green")

    # Draw
    plt.figure(figsize=(12, 8))
    nx.draw(G, pos,
            with_labels=True,
            node_size=3500,
            node_color=colors,
            font_size=7,
            arrows=True)

    plt.title("AI Flow: Heuristic → BFS → Recommendation")
    plt.show()


# ==============================
# Reset
# ==============================
def reset_fields():
    genre_var.set("All")
    rating_var.set("")
    year_var.set("")
    result_text.delete("1.0", tk.END)


# ==============================
# GUI
# ==============================
root = tk.Tk()
root.title("Smart Movie Recommender")
root.geometry("900x700")
root.configure(bg="#101820")

FONT_TITLE = ("Segoe UI", 20, "bold")
FONT_LABEL = ("Segoe UI", 12)
FONT_BTN = ("Segoe UI", 10, "bold")

tk.Label(root, text="🎬 Smart Movie Recommendation System",
         font=FONT_TITLE, bg="#101820", fg="white").pack(pady=10)

pref_frame = tk.Frame(root, bg="#1c1c1c", bd=2, relief="ridge")
pref_frame.pack(fill="x", padx=40, pady=15)

tk.Label(pref_frame, text="🎯 Preferences",
         font=("Segoe UI", 14, "bold"),
         bg="#1c1c1c", fg="white").pack(pady=10)

inner_frame = tk.Frame(pref_frame, bg="#1c1c1c")
inner_frame.pack()

tk.Label(inner_frame, text="Genre", font=FONT_LABEL,
         bg="#1c1c1c", fg="white").pack(pady=5)

genre_var = tk.StringVar(value="All")
ttk.Combobox(inner_frame, textvariable=genre_var,
             values=genre_list, state="readonly", width=65).pack()

tk.Label(inner_frame, text="Minimum Rating", font=FONT_LABEL,
         bg="#1c1c1c", fg="white").pack(pady=5)

rating_var = tk.StringVar()
tk.Entry(inner_frame, textvariable=rating_var, width=15).pack()

tk.Label(inner_frame, text="Release Year After", font=FONT_LABEL,
         bg="#1c1c1c", fg="white").pack(pady=5)

year_var = tk.StringVar()
tk.Entry(inner_frame, textvariable=year_var, width=15).pack()

btn_frame = tk.Frame(inner_frame, bg="#1c1c1c")
btn_frame.pack(pady=10)

tk.Button(btn_frame, text="Recommend", command=recommend_movies,
          bg="#e50914", fg="white", font=FONT_BTN, width=15).grid(row=0, column=0, padx=5)

tk.Button(btn_frame, text="Reset", command=reset_fields,
          bg="#444", fg="white", font=FONT_BTN, width=15).grid(row=0, column=1, padx=5)

tk.Button(btn_frame, text="🌳 Show Flow", command=show_flow,
          bg="#28a745", fg="white", font=FONT_BTN, width=15).grid(row=0, column=2, padx=5)

result_frame = tk.Frame(root, bg="#1c1c1c", bd=2, relief="ridge")
result_frame.pack(fill="both", expand=True, padx=40, pady=10)

tk.Label(result_frame, text="🎥 Recommendations",
         font=("Segoe UI", 14, "bold"),
         bg="#1c1c1c", fg="white").pack(pady=10)

scrollbar = tk.Scrollbar(result_frame)
scrollbar.pack(side="right", fill="y")

result_text = tk.Text(result_frame,
                      bg="#0d0d0d",
                      fg="#00e5ff",
                      font=("Consolas", 11),
                      wrap="word",
                      yscrollcommand=scrollbar.set)

result_text.pack(fill="both", expand=True, padx=10, pady=10)
scrollbar.config(command=result_text.yview)

root.mainloop()