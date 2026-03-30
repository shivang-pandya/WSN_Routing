# 🌐 WSN Dynamic Routing Simulator

An interactive web-based simulator for **Wireless Sensor Network (WSN)** routing using two nature-inspired **Soft Computing** algorithms — **Ant Colony Optimization (ACO)** and **Genetic Algorithm (GA)**. The application visualises how each algorithm discovers optimal paths through a weighted sensor network graph, step-by-step.

---

## ✨ Features

- **Interactive Graph Visualisation** — SVG-rendered network topology with 7 nodes (A–G) and weighted edges
- **Ant Colony Optimization (ACO)** — Simulates pheromone-based routing with configurable source/destination
  - Real-time pheromone intensity visualisation on edges
  - Iteration-by-iteration animated playback
  - Detailed iteration log with all ant paths and costs
- **Genetic Algorithm (GA)** — Evolves a population of routes using selection, crossover, and mutation
  - Population path overlay with colour-coded individuals
  - Generation-by-generation animated playback
  - Generation log with fitness tracking
- **Algorithm Comparison** — Side-by-side feature comparison table on the home page
- **Modern UI** — Glassmorphism design, gradient accents, smooth fade-in animations, and responsive layout

---

## 🗂️ Project Structure

```
Soft_computing/
├── app.py                  # Flask backend — graph definition, ACO & GA engines, API routes
├── requirements.txt        # Python dependencies
├── static/
│   └── css/
│       └── style.css       # Custom styles (glassmorphism, animations, scrollbar, etc.)
├── templates/
│   ├── base.html           # Base layout (navbar, footer, TailwindCSS config)
│   ├── index.html          # Home page — hero section, graph preview, algorithm cards
│   ├── aco.html            # ACO simulation page — controls, graph, iteration log
│   └── ga.html             # GA simulation page — controls, graph, generation log
└── README.md
```

---

## 🧠 Algorithms

### 🐜 Ant Colony Optimization (ACO)

| Parameter      | Default |
|----------------|---------|
| Number of Ants | 6       |
| Iterations     | 8       |
| Alpha (α)      | 1.0     |
| Beta (β)       | 2.0     |
| Evaporation (ρ)| 0.5     |
| Q (constant)   | 100     |

**How it works:**
1. Initialise pheromone τ = 1 on every edge
2. Each ant constructs a path probabilistically: **P(j) ∝ τ^α · η^β** where η = 1/distance
3. Evaporate all pheromones: τ ← (1 − ρ) · τ
4. Deposit pheromone on valid paths: Δτ = Q / cost
5. Repeat — shorter paths accumulate more pheromone

### 🧬 Genetic Algorithm (GA)

| Parameter      | Default |
|----------------|---------|
| Population Size| 8       |
| Generations    | 10      |
| Mutation Rate  | 0.3     |
| Elite Count    | 2       |

**How it works:**
1. Generate random valid paths as initial population (chromosomes)
2. Evaluate fitness = 1 / path_cost
3. Tournament selection (size 3) with elitism
4. Crossover at common intermediate nodes
5. Mutation — randomly re-route a sub-segment
6. Repeat — fitter routes survive across generations

---

## 📊 Network Topology

A 7-node undirected weighted graph:

```
    D──(2)──A──(4)──E──(3)──G
                │           │
               (3)         (4)
                │           │
    F──(5)──C──(2)──    ──B
        │               │
       (2)─────────────(2)
```

**Nodes:** A, B, C, D, E, F, G  
**Edges:** A–C (3), A–D (2), A–E (4), B–C (3), B–F (2), B–G (4), C–E (2), C–F (5), E–G (3)

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.7+**
- **pip** (Python package manager)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd Soft_computing
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   python app.py
   ```

4. **Open in browser**
   ```
   http://localhost:5000
   ```

---

## 🖥️ Usage

1. **Home Page (`/`)** — View the network topology and choose an algorithm
2. **ACO Page (`/aco`)** — Select source & destination nodes, click **Run Simulation**, and watch ants discover the optimal route with pheromone trail visualisation
3. **GA Page (`/ga`)** — Select source & destination nodes, click **Run Simulation**, and observe the population evolving toward the shortest path

---

## 🛠️ Tech Stack

| Layer      | Technology                          |
|------------|-------------------------------------|
| Backend    | Python, Flask                       |
| Frontend   | HTML5, JavaScript, Jinja2 Templates |
| Styling    | TailwindCSS (CDN), Custom CSS       |
| Typography | Inter (Google Fonts)                |
| Graphics   | SVG (inline, dynamically updated)   |

---

## 📡 API Endpoints

| Method | Endpoint    | Description                          | Request Body                             |
|--------|-------------|--------------------------------------|------------------------------------------|
| `GET`  | `/`         | Home page                            | —                                        |
| `GET`  | `/aco`      | ACO simulation page                  | —                                        |
| `GET`  | `/ga`       | GA simulation page                   | —                                        |
| `POST` | `/api/aco`  | Run ACO and return iteration data     | `{ "source": "A", "destination": "G" }`  |
| `POST` | `/api/ga`   | Run GA and return generation data     | `{ "source": "A", "destination": "G" }`  |

---

## 📄 License

This project is developed as part of the **Soft Computing (SC)** course at **Nirma University, Semester 6**.

---

> Built with 🐜 pheromones and 🧬 evolution
