import heapq
import re
import sys
from math import inf
from time import perf_counter


# Gjendja: state[r] = kolona e mbretereshes ne rreshtin r (indekset nga 0).
def available(state, row, n, blocked):
    return [c for c in range(n) if (row, c) not in blocked
            and all(c != old and abs(row - r) != abs(c - old)
                    for r, old in enumerate(state))]


def can_match(domains):
    # Cdo rresht duhet te marre nje kolone te ndryshme.
    matched = {}

    def assign(row, seen):
        for col in domains[row]:
            if col in seen:
                continue
            seen.add(col)
            if col not in matched or assign(matched[col], seen):
                matched[col] = row
                return True
        return False

    return all(assign(r, set()) for r in range(len(domains)))


def heuristic(state, n, blocked, method):
    remaining = n - len(state)
    if method == 1:
        return remaining
    domains = [available(state, r, n, blocked)
               for r in range(len(state), n)]
    if method == 2:
        # Penalizojme rreshtat me pak mundesi. Nuk eshte admissible.
        if any(not d for d in domains):
            return inf
        return remaining + sum(len(d) == 1 for d in domains)
    if method == 3:
        # Relaksimi SAT: nje zgjedhje per rresht, kolona te ndryshme.
        if not can_match(domains):
            return inf
        return remaining
    raise ValueError('Heuristika duhet te jete 1, 2 ose 3.')


def astar(n, blocked, method):
    start = ()
    h = heuristic(start, n, blocked, method)
    queue = [] if h == inf else [(h, 0, start)]
    expanded = 0
    while queue:
        f, _, state = heapq.heappop(queue)
        expanded += 1
        if len(state) == n:
            return state, expanded
        for col in available(state, len(state), n, blocked):
            child = state + (col,)
            g = len(child)
            h = heuristic(child, n, blocked, method)
            if h != inf:
                # Ne barazim te f, zgjedhim gjendjen me te thelle.
                heapq.heappush(queue, (g + h, -g, child))
    return None, expanded


def read_instance(path):
    with open(path, encoding='utf-8') as file:
        data = file.read()
    nums = [int(x) for x in re.findall(r'num\(\s*(\d+)\s*\)', data)]
    n = max(nums)
    blocked = {(int(r)-1, int(c)-1) for r, c in
               re.findall(r'block\(\s*(\d+)\s*,\s*(\d+)\s*\)', data)}
    return n, blocked


def valid(state, n, blocked):
    return (state is not None and len(state) == n and
            all(c in available(state[:r], r, n, blocked)
                for r, c in enumerate(state)))


def run(n, blocked):
    print(f'\nN = {n}, fusha te bllokuara: {len(blocked)}')
    for method in (1, 2, 3):
        start = perf_counter()
        state, nodes = astar(n, blocked, method)
        elapsed = perf_counter() - start
        print(f'H{method}: nyje={nodes}, koha={elapsed:.6f} s')
        if state is None:
            print('  Nuk ka zgjidhje.')
        else:
            assert valid(state, n, blocked)
            print(' ', ' '.join(f'queen({r+1},{c+1}).' for r, c in enumerate(state)))
            if method == 3:
                for r in range(n):
                    print('  ', ' '.join('Q' if state[r] == c else
                                        '#' if (r, c) in blocked else '.'
                                        for c in range(n)))


if __name__ == '__main__':
    if len(sys.argv) > 1:
        run(*read_instance(sys.argv[1]))
    else:
        # Shembulli nga KU Leuven dhe dy raste shtese.
        run(4, {(0, 0), (1, 1), (3, 2)})
        run(8, {(0, 0), (1, 2), (2, 5), (4, 3), (6, 6)})
        # Dy rreshta kane vetem te njejten kolone te lire.
        run(4, {(r, c) for r in (0, 1) for c in (1, 2, 3)})
