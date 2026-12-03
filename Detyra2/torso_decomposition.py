import argparse
import json
import math
import random
from itertools import combinations
from time import perf_counter
from urllib.request import urlretrieve

# Grafi i vogel ilustrues nga dokumentacioni zyrtar i ESA SpOC3.
EXAMPLE = [(0, 1), (0, 2), (1, 6), (2, 8), (3, 8),
           (3, 9), (4, 5), (4, 6), (4, 7)]


def read_graph(path):
    with open(path, encoding='utf-8') as file:
        return [tuple(map(int, line.split())) for line in file
                if line.strip() and not line.startswith('#')]


def graph_from_edges(edges):
    n = max(max(u, v) for u, v in edges) + 1
    graph = [set() for _ in range(n)]
    for u, v in edges:
        if u != v:
            graph[u].add(v)
            graph[v].add(u)
    return graph


def eliminate(graph, u):
    # Para largimit te u, lidhim te gjithe fqinjet e mbetur.
    neighbors = list(graph[u])
    for v in neighbors:
        graph[v].remove(u)
    for v, w in combinations(neighbors, 2):
        graph[v].add(w)
        graph[w].add(v)
    graph[u].clear()
    return len(neighbors)


def widths(graph, order):
    work = [neighbors.copy() for neighbors in graph]
    degrees = []
    for u in order:
        # ESA: renditjet me gjeresi te plote mbi 500 penalizohen.
        if len(work[u]) > 500:
            return None
        degrees.append(eliminate(work, u))
    # widths[t] = maksimumi i shkalleve dalese prej t deri ne fund.
    suffix = degrees[:]
    for i in range(len(suffix)-2, -1, -1):
        suffix[i] = max(suffix[i], suffix[i+1])
    return suffix


def min_degree_order(graph):
    work = [neighbors.copy() for neighbors in graph]
    remaining = set(range(len(graph)))
    order = []
    while remaining:
        u = min(remaining, key=lambda v: (len(work[v]), v))
        if len(work[u]) > 500:
            raise ValueError('Renditja fillestare tejkalon kufirin 500.')
        eliminate(work, u)
        remaining.remove(u)
        order.append(u)
    return order


def best_threshold(suffix, weight):
    # Minimizojme t dhe gjeresine njekohesisht, me pesha te ndryshme.
    t = min(range(len(suffix)), key=lambda i: suffix[i] + weight*i)
    return suffix[t] + weight*t


def add_to_archive(archive, order, suffix):
    # Per cdo t ruajme renditjen me gjeresine me te vogel.
    for t, width in enumerate(suffix):
        if t not in archive or width < archive[t][0]:
            archive[t] = (width, order)


def local_search(graph, iterations, seed, annealing):
    rng = random.Random(seed)
    n = len(graph)
    initial = min_degree_order(graph)
    initial_widths = widths(graph, initial)
    archive = {}
    add_to_archive(archive, initial, initial_widths)
    # Pesha te vogla favorizojne gjeresine; pesha te medha madhesine.
    for weight in (1/n, 5/n, 20/n):
        order = initial[:]
        score = best_threshold(initial_widths, weight)
        for step in range(iterations):
            candidate = order[:]
            a, b = rng.sample(range(n), 2)
            candidate[a], candidate[b] = candidate[b], candidate[a]
            suffix = widths(graph, candidate)
            if suffix is None:
                continue
            add_to_archive(archive, candidate, suffix)
            new_score = best_threshold(suffix, weight)
            # Hill climbing pranon vetem permiresime ose barazime.
            # Simulated annealing mund te pranoje edhe nje levizje me te keqe.
            temperature = max(0.01, 2 * (1 - step / max(1, iterations)))
            if new_score <= score or (annealing and
                    rng.random() < math.exp((score-new_score)/temperature)):
                order, score = candidate, new_score
    return archive


def pareto(archive):
    # Me rritjen e t, madhesia ulet. Nje pike mbetet vetem nese
    # gjeresia eshte rreptesisht me e vogel se ne pikat me t me te vogel.
    result = []
    best_width = math.inf
    for t in sorted(archive):
        width, order = archive[t]
        if width < best_width:
            result.append((t, width, order))
            best_width = width
    return result


def print_front(name, front, n):
    print('\n' + name)
    print('t | Madhesia | Gjeresia')
    for t, width, _ in front:
        print(f'{t:4} | {n-t:8} | {width:8}')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('graph', nargs='?', help='Skedari .gr me nga dy nyje per rresht')
    parser.add_argument('--download', choices=['easy', 'medium', 'hard'])
    parser.add_argument('--iterations', type=int, default=60,
                        help='Iteracione per secilen peshe dhe metode')
    parser.add_argument('--seed', type=int, default=42)
    parser.add_argument('--output', default='torso_results.json')
    parser.add_argument('--problem', choices=['small-graph', 'medium-graph', 'large-graph'])
    args = parser.parse_args()
    if args.iterations < 0:
        parser.error('Numri i iteracioneve nuk mund te jete negativ.')
    path = args.graph
    problem = args.problem
    if args.download:
        path = args.download + '.gr'
        urlretrieve('https://api.optimize.esa.int/data/spoc3/torso/' + path, path)
        problem = {'easy': 'small-graph', 'medium': 'medium-graph',
                   'hard': 'large-graph'}[args.download]
    edges = read_graph(path) if path else EXAMPLE
    graph = graph_from_edges(edges)
    n = len(graph)
    if n < 2:
        parser.error('Grafi duhet te kete se paku dy nyje.')
    print(f'Grafi: {n} nyje, {len(edges)} brinje')
    # Kontrolli i shembullit te publikuar nga ESA: t=6, width=2.
    if not path:
        assert widths(graph, [0,1,2,4,5,3,6,8,9,7])[6] == 2
    start = perf_counter()
    initial = min_degree_order(graph)
    baseline = {}
    add_to_archive(baseline, initial, widths(graph, initial))
    print_front('Renditja fillestare (min-degree)', pareto(baseline), n)
    hc = local_search(graph, args.iterations, args.seed, False)
    sa = local_search(graph, args.iterations, args.seed, True)
    print_front('Hill Climbing', pareto(hc), n)
    print_front('Simulated Annealing', pareto(sa), n)
    for t, (width, order) in sa.items():
        if t not in hc or width < hc[t][0]:
            hc[t] = (width, order)
    front = pareto(hc)
    print_front('Pareto: rezultatet e kombinuara', front, n)
    # ESA lejon deri ne 20 vektore. Nese ka me shume, marrim pika te shperndara.
    if len(front) > 20:
        front = [front[round(i*(len(front)-1)/19)] for i in range(20)]
    for t, width, order in front:
        assert sorted(order) == list(range(n)) and widths(graph, order)[t] == width
    vectors = [order + [t] for t, _, order in front]
    if problem:
        data = [{'decisionVector': vectors, 'problem': problem,
                 'challenge': 'spoc-3-torso-decompositions'}]
    else:
        data = [{'decisionVector': order + [t], 'size': n-t, 'width': width}
                for t, width, order in front]
    with open(args.output, 'w', encoding='utf-8') as file:
        json.dump(data, file, indent=2)
    print(f'Koha: {perf_counter()-start:.6f} s; rezultati: {args.output}')


if __name__ == '__main__':
    main()
