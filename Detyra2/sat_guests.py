import argparse

GUESTS = 100
TABLES = 10
# Te dhena shembull, sepse listat reale nuk jane dhene ne detyre.
MEN = set(range(1, 51))
WOMEN = set(range(51, 101))
APART = [(1, 2), (5, 16), (20, 51), (60, 61), (35, 98)]
TOGETHER = [(1, 51), (2, 52), (3, 13), (25, 75), (40, 90)]


def x(guest, table):
    return (guest - 1) * TABLES + table


class CNF:
    def __init__(self):
        self.variables = GUESTS * TABLES
        self.clauses = []
        self.counters = []

    def add(self, *clause):
        self.clauses.append(clause)

    def new_var(self):
        self.variables += 1
        return self.variables

    def at_most(self, literals, k):
        # Numerues sekuencial: s[i][j-1] tregon te pakten j vlera true
        # nder i+1 literalet e para. Implikimet mjaftojne per kufirin.
        if k < 0:
            self.add()
            return
        if k >= len(literals):
            return
        if k == 0:
            for a in literals:
                self.add(-a)
            return
        s = [[self.new_var() for j in range(k)] for a in literals]
        for i, a in enumerate(literals):
            self.add(-a, s[i][0])
            if i > 0:
                self.add(-a, -s[i-1][k-1])
                for j in range(k):
                    self.add(-s[i-1][j], s[i][j])
                for j in range(1, k):
                    self.add(-a, -s[i-1][j-1], s[i][j])
        self.counters.append((literals, s))

    def write(self, path):
        with open(path, 'w', encoding='utf-8') as file:
            file.write(f'p cnf {self.variables} {len(self.clauses)}\n')
            for clause in self.clauses:
                file.write(' '.join(map(str, clause)) + ' 0\n')

    def check(self, true_vars):
        return all(any((lit > 0) == (abs(lit) in true_vars) for lit in clause)
                   for clause in self.clauses)

    def extend_assignment(self, true_vars):
        # Vlerat e variablave ndihmese per nje ulje te propozuar.
        true_vars = set(true_vars)
        for literals, s in self.counters:
            count = 0
            for a, row in zip(literals, s):
                count += (a > 0) == (abs(a) in true_vars)
                for j, var in enumerate(row, 1):
                    if count >= j:
                        true_vars.add(var)
        return true_vars


def build_formula(men, women, apart, together):
    if men & women or men | women != set(range(1, GUESTS + 1)):
        raise ValueError('Listat e gjinive duhet te mbulojne 100 mysafiret.')
    cnf = CNF()
    # 1. Secili mysafir ne saktesisht nje tavoline.
    for guest in range(1, GUESTS + 1):
        lits = [x(guest, t) for t in range(1, TABLES + 1)]
        cnf.add(*lits)
        for i in range(TABLES):
            for j in range(i + 1, TABLES):
                cnf.add(-lits[i], -lits[j])
    for t in range(1, TABLES + 1):
        # 2. Jo me shume se 10. Me 100 persona dhe 10 tavolina,
        # kjo garanton saktesisht 10 ne secilen.
        cnf.at_most([x(g, t) for g in range(1, GUESTS + 1)], 10)
        # 3. |M-F| <= 3 me M+F=10: nga 4 deri ne 6 per secilen gjini.
        cnf.at_most([x(g, t) for g in sorted(men)], 6)
        cnf.at_most([x(g, t) for g in sorted(women)], 6)
        # 4. Ciftet qe nuk lejohen bashke.
        for a, b in apart:
            cnf.add(-x(a, t), -x(b, t))
        # 5. Ciftet qe duhet te ulen bashke (ekuivalence).
        for a, b in together:
            cnf.add(-x(a, t), x(b, t))
            cnf.add(x(a, t), -x(b, t))
    return cnf


def sample_seating():
    # Shembull i nje modeli SAT: 5 burra dhe 5 gra per tavoline.
    return {g: (g - 1) % TABLES + 1 for g in range(1, GUESTS + 1)}


def valid(seating, men, women, apart, together):
    if set(seating) != set(range(1, GUESTS + 1)):
        return False
    for t in range(1, TABLES + 1):
        guests = {g for g in seating if seating[g] == t}
        if len(guests) != 10 or abs(len(guests & men) - len(guests & women)) > 3:
            return False
    return (all(seating[a] != seating[b] for a, b in apart) and
            all(seating[a] == seating[b] for a, b in together))


def solve(cnf):
    # Opsionale: nje SAT solver i jashtem per lista te tjera.
    from pysat.solvers import Glucose3
    with Glucose3(bootstrap_with=cnf.clauses) as solver:
        if not solver.solve():
            return None
        model = set(lit for lit in solver.get_model() if lit > 0)
    assert cnf.check(model)
    return {g: t for g in range(1, GUESTS+1) for t in range(1, TABLES+1)
            if x(g, t) in model}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--solve', action='store_true', help='Perdor python-sat')
    parser.add_argument('--output', default='guests.cnf')
    args = parser.parse_args()
    cnf = build_formula(MEN, WOMEN, APART, TOGETHER)
    cnf.write(args.output)
    print(f'CNF: {cnf.variables} variabla, {len(cnf.clauses)} klauzola')
    print('Skedari:', args.output)
    if args.solve:
        try:
            seating = solve(cnf)
        except ImportError:
            raise SystemExit('Instalo: python -m pip install python-sat')
    else:
        seating = sample_seating()
        model = cnf.extend_assignment({x(g, t) for g, t in seating.items()})
        assert cnf.check(model), 'Modeli i shembullit nuk e ploteson CNF.'
        print('Modeli i shembullit eshte verifikuar ne cdo klauzole.')
    if seating is None:
        print('UNSAT: nuk ka zgjidhje.')
    else:
        assert valid(seating, MEN, WOMEN, APART, TOGETHER)
        print('SAT: ulja eshte valide.')
        for t in range(1, TABLES + 1):
            guests = [g for g in sorted(seating) if seating[g] == t]
            print(f'Tavolina {t:2}:', ', '.join(f'M{g}' for g in guests),
                  f'({len(set(guests) & MEN)} B / {len(set(guests) & WOMEN)} G)')
