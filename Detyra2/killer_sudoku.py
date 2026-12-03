from itertools import permutations
from time import perf_counter

DIGITS = set(range(1, 10))
# Cdo cage: (shuma, lista e qelizave). Koordinatat fillojne nga 1.
CAGES = [
    (8, [(1, 1), (1, 2)]),
    (12, [(1, 3), (1, 4), (2, 3)]),
    (20, [(1, 5), (2, 5), (3, 5)]),
    (17, [(1, 6), (1, 7)]),
    (11, [(1, 8), (1, 9), (2, 9)]),
    (22, [(2, 1), (2, 2), (3, 2)]),
    (12, [(2, 4), (3, 4), (3, 3)]),
    (12, [(2, 6), (2, 7), (2, 8)]),
    (9, [(3, 1), (4, 1)]),
    (8, [(3, 6), (3, 7), (4, 6)]),
    (13, [(3, 8), (3, 9)]),
    (11, [(4, 2), (5, 2), (5, 1)]),
    (24, [(4, 3), (4, 4), (5, 4)]),
    (11, [(4, 5), (5, 5)]),
    (13, [(4, 7), (4, 8), (5, 7)]),
    (4, [(4, 9), (5, 9)]),
    (10, [(5, 3), (6, 3), (7, 3)]),
    (14, [(5, 6), (6, 6), (7, 6)]),
    (14, [(5, 8), (6, 8)]),
    (18, [(6, 1), (7, 1), (8, 1)]),
    (15, [(6, 2), (7, 2), (8, 2)]),
    (14, [(6, 4), (7, 4)]),
    (6, [(6, 5), (7, 5), (8, 5)]),
    (16, [(6, 7), (7, 7), (8, 7)]),
    (10, [(6, 9), (7, 9)]),
    (18, [(7, 8), (8, 8), (9, 8)]),
    (12, [(8, 3), (9, 3)]),
    (6, [(8, 4), (9, 4)]),
    (23, [(8, 6), (9, 6), (9, 5)]),
    (14, [(8, 9), (9, 9)]),
    (7, [(9, 1), (9, 2)]),
    (1, [(9, 7)]),
]


def solve(cages, limit=1):
    board = [[0] * 9 for _ in range(9)]
    rows = [set() for _ in range(9)]
    cols = [set() for _ in range(9)]
    boxes = [set() for _ in range(9)]
    cage_cells = []
    options = []
    cell_cage = {}
    for total, cells in cages:
        cells = [(r-1, c-1) for r, c in cells]
        i = len(cage_cells)
        cage_cells.append(cells)
        # Permutimet garantojne shumen dhe mos-perseritjen ne cage.
        options.append([p for p in permutations(range(1, 10), len(cells))
                        if sum(p) == total])
        for j, (r, c) in enumerate(cells):
            if not (0 <= r < 9 and 0 <= c < 9) or (r, c) in cell_cage:
                raise ValueError('Qelize e pavlefshme ose e perseritur.')
            cell_cage[r, c] = (i, j)
    if len(cell_cage) != 81:
        raise ValueError('Cages duhet te mbulojne 81 qelizat.')

    def box(r, c):
        return (r // 3) * 3 + c // 3

    solutions = []
    nodes = 0

    def backtrack():
        nonlocal nodes
        nodes += 1
        # Forward checking: largojme kombinimet qe bien ndesh me vlerat aktuale.
        domains = {}
        for i, cells in enumerate(cage_cells):
            possible = []
            for p in options[i]:
                if all(board[r][c] == v if board[r][c] else
                       v not in rows[r] and v not in cols[c] and v not in boxes[box(r, c)]
                       for (r, c), v in zip(cells, p)):
                    possible.append(p)
            if not possible:
                return
            for j, (r, c) in enumerate(cells):
                if board[r][c] == 0:
                    domains[r, c] = {p[j] for p in possible}
        if not domains:
            solutions.append([row[:] for row in board])
            return
        # MRV: zgjidhim qelizen me numrin me te vogel te vlerave.
        r, c = min(domains, key=lambda cell: len(domains[cell]))
        b = box(r, c)
        for v in sorted(domains[r, c]):
            board[r][c] = v
            rows[r].add(v)
            cols[c].add(v)
            boxes[b].add(v)
            backtrack()
            board[r][c] = 0
            rows[r].remove(v)
            cols[c].remove(v)
            boxes[b].remove(v)
            if len(solutions) >= limit:
                return

    backtrack()
    return solutions, nodes


def valid(board, cages):
    for r in range(9):
        if set(board[r]) != DIGITS or {board[c][r] for c in range(9)} != DIGITS:
            return False
    for r in (0, 3, 6):
        for c in (0, 3, 6):
            if {board[i][j] for i in range(r, r+3) for j in range(c, c+3)} != DIGITS:
                return False
    for total, cells in cages:
        values = [board[r-1][c-1] for r, c in cells]
        if sum(values) != total or len(set(values)) != len(values):
            return False
    return True


if __name__ == '__main__':
    start = perf_counter()
    # Kerkojme deri ne dy zgjidhje per te verifikuar unicitetin.
    solutions, nodes = solve(CAGES, limit=2)
    print(f'Nyje: {nodes}, koha: {perf_counter()-start:.6f} s')
    if not solutions:
        print('Nuk ka zgjidhje.')
    else:
        board = solutions[0]
        assert valid(board, CAGES)
        print('Zgjidhja:')
        for r, row in enumerate(board):
            if r and r % 3 == 0:
                print('------+-------+------')
            print(' | '.join(' '.join(map(str, row[c:c+3])) for c in (0, 3, 6)))
        print('Zgjidhje unike.' if len(solutions) == 1 else 'Ka me shume se nje zgjidhje.')
