import random
import math
import json
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# ---------------------------------------------------------------------------
# Graph Topology  (undirected, weighted)
# ---------------------------------------------------------------------------
GRAPH = {
    'A': {'C': 3, 'D': 2, 'E': 4},
    'B': {'C': 3, 'F': 2, 'G': 4},
    'C': {'A': 3, 'B': 3, 'F': 5, 'E': 2},
    'D': {'A': 2},
    'E': {'A': 4, 'C': 2, 'G': 3},
    'F': {'C': 5, 'B': 2},
    'G': {'B': 4, 'E': 3},
}

NODES = sorted(GRAPH.keys())

EDGES = []
_seen = set()
for u in GRAPH:
    for v, w in GRAPH[u].items():
        key = tuple(sorted([u, v]))
        if key not in _seen:
            _seen.add(key)
            EDGES.append({'source': key[0], 'target': key[1], 'weight': w})

# Node positions for SVG rendering (shared between front-end & back-end)
NODE_POS = {
    'A': (150, 200),
    'C': (350, 120),
    'D': (80,  350),
    'E': (250, 350),
    'F': (550, 80),
    'B': (500, 200),
    'G': (450, 350),
}

# =========================================================================
#  ANT COLONY OPTIMIZATION
# =========================================================================

def aco_simulate(source, destination, num_ants=6, iterations=8,
                 alpha=1.0, beta=2.0, evaporation=0.5, Q=100):
    """Run ACO and return per-iteration data for visualisation."""

    # Initialise pheromones
    pheromone = {}
    for u in GRAPH:
        for v in GRAPH[u]:
            pheromone[(u, v)] = 1.0

    best_path = None
    best_cost = float('inf')
    history = []  # per-iteration snapshots

    for it in range(1, iterations + 1):
        all_paths = []

        for _ in range(num_ants):
            path = [source]
            visited = {source}
            current = source

            while current != destination:
                neighbors = {n: w for n, w in GRAPH[current].items()
                             if n not in visited}
                if not neighbors:
                    break  # dead-end

                # Probability calculation
                denom = 0.0
                probs = {}
                for n, w in neighbors.items():
                    tau = pheromone[(current, n)] ** alpha
                    eta = (1.0 / w) ** beta
                    probs[n] = tau * eta
                    denom += tau * eta

                # Roulette-wheel selection
                r = random.random()
                cumul = 0.0
                chosen = None
                for n, p in probs.items():
                    cumul += p / denom
                    if r <= cumul:
                        chosen = n
                        break
                if chosen is None:
                    chosen = list(probs.keys())[-1]

                path.append(chosen)
                visited.add(chosen)
                current = chosen

            if path[-1] == destination:
                cost = sum(GRAPH[path[i]][path[i + 1]]
                           for i in range(len(path) - 1))
                all_paths.append((path, cost))

        # Evaporate
        for key in pheromone:
            pheromone[key] *= (1 - evaporation)

        # Deposit
        for path, cost in all_paths:
            deposit = Q / cost
            for i in range(len(path) - 1):
                pheromone[(path[i], path[i + 1])] += deposit
                pheromone[(path[i + 1], path[i])] += deposit

        # Track best
        for path, cost in all_paths:
            if cost < best_cost:
                best_cost = cost
                best_path = list(path)

        # Snapshot
        pheromone_snapshot = {}
        for (u, v), val in pheromone.items():
            key_str = f"{u}-{v}"
            pheromone_snapshot[key_str] = round(val, 3)

        history.append({
            'iteration': it,
            'paths': [{'path': p, 'cost': c} for p, c in all_paths],
            'best_path': list(best_path) if best_path else [],
            'best_cost': best_cost if best_cost < float('inf') else None,
            'pheromone': pheromone_snapshot,
        })

    return {
        'source': source,
        'destination': destination,
        'best_path': best_path,
        'best_cost': best_cost if best_cost < float('inf') else None,
        'iterations': history,
        'params': {
            'num_ants': num_ants,
            'iterations': iterations,
            'alpha': alpha,
            'beta': beta,
            'evaporation': evaporation,
            'Q': Q,
        }
    }


# =========================================================================
#  GENETIC ALGORITHM
# =========================================================================

def _random_path(source, destination, max_len=10):
    """Generate a random valid path using DFS with randomisation."""
    stack = [(source, [source], {source})]
    paths_found = []
    attempts = 0
    while stack and attempts < 200:
        attempts += 1
        current, path, visited = stack.pop()
        if current == destination:
            return path
        neighbors = list(GRAPH[current].keys())
        random.shuffle(neighbors)
        for n in neighbors:
            if n not in visited and len(path) < max_len:
                stack.append((n, path + [n], visited | {n}))
    return None


def _path_cost(path):
    cost = 0
    for i in range(len(path) - 1):
        if path[i + 1] in GRAPH[path[i]]:
            cost += GRAPH[path[i]][path[i + 1]]
        else:
            return float('inf')  # invalid
    return cost


def _is_valid_path(path, source, destination):
    if not path or path[0] != source or path[-1] != destination:
        return False
    for i in range(len(path) - 1):
        if path[i + 1] not in GRAPH[path[i]]:
            return False
    if len(path) != len(set(path)):
        return False
    return True


def _crossover(p1, p2, source, destination):
    """Order-based crossover: find common intermediate nodes."""
    common = set(p1[1:-1]) & set(p2[1:-1])
    if not common:
        return list(p1), list(p2)

    cx = random.choice(list(common))
    # Split at the common node
    i1 = p1.index(cx)
    i2 = p2.index(cx)
    child1 = p1[:i1] + p2[i2:]
    child2 = p2[:i2] + p1[i1:]

    # Validate – remove loops
    def dedup(path):
        seen = set()
        result = []
        for n in path:
            if n not in seen:
                seen.add(n)
                result.append(n)
        return result

    child1 = dedup(child1)
    child2 = dedup(child2)
    return child1, child2


def _mutate(path, source, destination, mutation_rate=0.3):
    """Randomly re-route a sub-segment."""
    if random.random() > mutation_rate or len(path) <= 2:
        return path

    # Pick two random interior indices
    if len(path) <= 3:
        return path
    i = random.randint(1, len(path) - 2)
    # Try to find an alternative sub-path from path[i] to destination
    sub = _random_path(path[i], destination)
    if sub:
        new_path = path[:i] + sub
        # de-dup
        seen = set()
        result = []
        for n in new_path:
            if n not in seen:
                seen.add(n)
                result.append(n)
        if _is_valid_path(result, source, destination):
            return result
    return path


def ga_simulate(source, destination, pop_size=8, generations=10,
                mutation_rate=0.3, elite_count=2):
    """Run GA and return per-generation data for visualisation."""

    # Generate initial population
    population = []
    attempts = 0
    while len(population) < pop_size and attempts < 500:
        attempts += 1
        p = _random_path(source, destination)
        if p and p not in population:
            population.append(p)

    if not population:
        return {'error': f'No path exists from {source} to {destination}'}

    # Pad if needed
    while len(population) < pop_size:
        population.append(list(random.choice(population)))

    history = []
    best_ever = None
    best_ever_cost = float('inf')

    for gen in range(1, generations + 1):
        # Evaluate fitness
        scored = []
        for p in population:
            c = _path_cost(p)
            fitness = 1.0 / c if c > 0 and c < float('inf') else 0
            scored.append({'path': p, 'cost': c, 'fitness': round(fitness, 4)})

        scored.sort(key=lambda x: x['cost'])

        # Track best
        if scored[0]['cost'] < best_ever_cost:
            best_ever_cost = scored[0]['cost']
            best_ever = list(scored[0]['path'])

        # Selection – elitism + tournament
        new_pop = [list(s['path']) for s in scored[:elite_count]]

        while len(new_pop) < pop_size:
            # Tournament selection (size 3)
            t_size = min(3, len(scored))
            t1 = min(random.sample(scored, t_size), key=lambda x: x['cost'])
            t2 = min(random.sample(scored, t_size), key=lambda x: x['cost'])

            c1, c2 = _crossover(t1['path'], t2['path'], source, destination)

            c1 = _mutate(c1, source, destination, mutation_rate)
            c2 = _mutate(c2, source, destination, mutation_rate)

            if _is_valid_path(c1, source, destination):
                new_pop.append(c1)
            if len(new_pop) < pop_size and _is_valid_path(c2, source, destination):
                new_pop.append(c2)

        # Fill remainder if crossover didn't yield enough valid children
        while len(new_pop) < pop_size:
            p = _random_path(source, destination)
            if p:
                new_pop.append(p)

        population = new_pop[:pop_size]

        history.append({
            'generation': gen,
            'population': scored,
            'best_path': list(best_ever) if best_ever else [],
            'best_cost': best_ever_cost if best_ever_cost < float('inf') else None,
        })

    return {
        'source': source,
        'destination': destination,
        'best_path': best_ever,
        'best_cost': best_ever_cost if best_ever_cost < float('inf') else None,
        'generations': history,
        'params': {
            'pop_size': pop_size,
            'generations': generations,
            'mutation_rate': mutation_rate,
            'elite_count': elite_count,
        }
    }


# =========================================================================
#  ROUTES
# =========================================================================

@app.route('/')
def index():
    return render_template('index.html', nodes=NODES, edges=EDGES,
                           node_pos=NODE_POS)


@app.route('/aco')
def aco_page():
    return render_template('aco.html', nodes=NODES, edges=EDGES,
                           node_pos=NODE_POS)


@app.route('/ga')
def ga_page():
    return render_template('ga.html', nodes=NODES, edges=EDGES,
                           node_pos=NODE_POS)


@app.route('/api/aco', methods=['POST'])
def api_aco():
    data = request.get_json(force=True)
    src = data.get('source', 'A')
    dst = data.get('destination', 'G')
    result = aco_simulate(src, dst)
    return jsonify(result)


@app.route('/api/ga', methods=['POST'])
def api_ga():
    data = request.get_json(force=True)
    src = data.get('source', 'A')
    dst = data.get('destination', 'G')
    result = ga_simulate(src, dst)
    return jsonify(result)


if __name__ == '__main__':
    app.run(debug=True, port=5000)
