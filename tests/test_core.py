import random
import unittest
from fractions import Fraction

from locdom_lab.core import (
    DENSITY, MODES, PATTERNS, Problem, SQUARE_STEPS, ball,
    best_pattern_repair, constraints, defect_D, exact_min, excess,
    is_code_direct, joint_obstruction, patch_adj, pattern_code,
    pattern_histogram, pattern_marked, period_order, phase_words,
    point_group, seam_code, stabilizer_shifts, torus_adj,
)


class TestPatterns(unittest.TestCase):
    def test_density(self):
        self.assertEqual(DENSITY, Fraction(21, 95))
        self.assertEqual(len(PATTERNS[95]), 21)
        self.assertEqual(len(PATTERNS[190]), 42)
        self.assertEqual(Fraction(len(PATTERNS[190]), 190), DENSITY)

    def test_histogram_95_matches_paper(self):
        sizes, diffs, edges, viol = pattern_histogram(95)
        self.assertEqual(dict(sizes), {1: 51, 2: 36, 3: 8})
        self.assertEqual(dict(diffs), {1: 78, 2: 63, 3: 18})
        self.assertEqual(edges, 159)
        self.assertEqual(viol, 0)

    def test_histogram_190_matches_paper(self):
        sizes, diffs, edges, viol = pattern_histogram(190)
        self.assertEqual(dict(sizes), {1: 100, 2: 76, 3: 14})
        self.assertEqual(dict(diffs), {1: 148, 2: 138, 3: 32})
        self.assertEqual(edges, 318)
        self.assertEqual(viol, 0)

    def test_period_orders(self):
        # Paper: orders of e, f, e+f are 95,95,95 for P95; 190,95,190 for P190.
        self.assertEqual([period_order(s, 95) for s in
                          [(1, 0), (0, 1), (1, 1)]], [95, 95, 95])
        self.assertEqual([period_order(s, 190) for s in
                          [(1, 0), (0, 1), (1, 1)]], [190, 95, 190])

    def test_stabilizer_trivial(self):
        self.assertEqual(stabilizer_shifts(95), [0])
        self.assertEqual(stabilizer_shifts(190), [0])

    def test_point_group_order(self):
        self.assertEqual(len(point_group()), 12)

    def test_ball_sizes(self):
        self.assertEqual([len(ball(r)) for r in range(5)],
                         [1, 7, 19, 37, 61])

    def test_phase_word_counts(self):
        w95 = phase_words(95)
        w190 = phase_words(190)
        self.assertEqual(len(w95), 570)
        self.assertEqual(len(w190), 1140)
        self.assertTrue(w95.isdisjoint(w190))

    def test_joint_obstruction(self):
        det, rows = joint_obstruction()
        self.assertEqual(det, 285)
        # Each vector is a period of some phase...
        self.assertTrue(any(ra == 0 for ra, _ in rows))
        self.assertTrue(any(rb == 0 for _, rb in rows))
        # ...but no orientation admits both.
        self.assertFalse(any(ra == 0 and rb == 0 for ra, rb in rows))
        # Paper's residue sets.
        self.assertEqual({rb for ra, rb in rows if ra == 0}, {38, 57})
        self.assertEqual({ra for ra, rb in rows if rb == 0},
                         {30, 45, 50, 65})


class TestFormulation(unittest.TestCase):
    def test_hitting_equivalence_exhaustive_4x4(self):
        adj = torus_adj(4, 4)
        for mode in MODES:
            prob = Problem(adj, mode)
            for mask in range(1 << 16):
                code = {v for v in range(16) if mask >> v & 1}
                self.assertEqual(prob.legal(code),
                                 is_code_direct(adj, code, mode),
                                 (mode, mask))

    def test_hitting_equivalence_random_graphs(self):
        rng = random.Random(7)
        for _ in range(60):
            n = rng.randint(4, 11)
            adj = [set() for _ in range(n)]
            for x in range(n):
                for y in range(x + 1, n):
                    if rng.random() < 0.35:
                        adj[x].add(y)
                        adj[y].add(x)
            for mode in MODES:
                prob = Problem(adj, mode)
                for _ in range(40):
                    code = {v for v in range(n) if rng.random() < 0.3}
                    self.assertEqual(prob.legal(code),
                                     is_code_direct(adj, code, mode))

    def test_adding_sensors_preserves_legality(self):
        adj = torus_adj(6, 6)
        prob = Problem(adj)
        code = prob.greedy()
        self.assertTrue(prob.legal(code))
        for v in range(36):
            self.assertTrue(prob.legal(code | {v}))

    def test_constraint_sizes_torus(self):
        adj = torus_adj(10, 10)
        cons = constraints(adj, "lld")
        sizes = sorted({len(c) for c in cons})
        self.assertTrue(all(2 <= s <= 10 for s in sizes))


class TestExact(unittest.TestCase):
    def test_exact_small_tori(self):
        expected = {(4, 4): 4, (5, 5): 6, (6, 6): 8, (5, 6): 7}
        for (m, n), k in expected.items():
            size, code, _ = exact_min(torus_adj(m, n), ub_restarts=20)
            self.assertEqual(size, k, (m, n))
            self.assertTrue(is_code_direct(torus_adj(m, n), code))

    def test_exact_modes_5x5(self):
        adj = torus_adj(5, 5)
        self.assertEqual(exact_min(adj, "dom", ub_restarts=20)[0], 4)
        self.assertEqual(exact_min(adj, "lld", ub_restarts=20)[0], 6)
        self.assertEqual(exact_min(adj, "ld", ub_restarts=20)[0], 7)
        self.assertEqual(exact_min(adj, "id", ub_restarts=20)[0], 7)

    def test_exact_square_5x5(self):
        adj = torus_adj(5, 5, steps=SQUARE_STEPS)
        self.assertEqual(exact_min(adj, ub_restarts=20)[0], 5)

    def test_fractional_lb_below_exact(self):
        adj = torus_adj(6, 6)
        lb = Problem(adj).fractional_packing_lb()
        self.assertLessEqual(lb, 8)
        # Greedy dual ascent is weak here: 4.0 vs exact 8.
        self.assertGreater(lb, 3.5)


class TestConstructions(unittest.TestCase):
    def test_pattern_on_95_torus(self):
        adj = torus_adj(95, 95)
        code = pattern_code(95, 95)
        self.assertEqual(len(code), 21 * 95)
        self.assertTrue(is_code_direct(adj, code))
        self.assertEqual(excess(len(code), 95, 95), 0)

    def test_seam_legal_and_bound(self):
        for m, n in [(3, 3), (5, 7), (10, 10), (20, 13), (96, 95),
                     (95, 96), (10, 95)]:
            code = seam_code(m, n)
            self.assertTrue(is_code_direct(torus_adj(m, n), code), (m, n))
            self.assertLessEqual(excess(len(code), m, n), 2 * defect_D(m, n))

    def test_seam_zero_excess_when_divisible(self):
        code = seam_code(190, 95)
        self.assertEqual(excess(len(code), 190, 95), 0)

    def test_pattern_projection_illegal_off_period(self):
        for m, n in [(10, 10), (20, 20), (95, 10)]:
            self.assertFalse(is_code_direct(torus_adj(m, n),
                                            pattern_code(m, n)))

    def test_pattern_repair_beats_greedy_20x20(self):
        adj = torus_adj(20, 20)
        prob = Problem(adj)
        greedy = min((prob.greedy(random.Random(s)) for s in range(10)),
                     key=len)
        repaired = best_pattern_repair(20, 20)
        self.assertTrue(prob.legal(repaired))
        self.assertLess(len(repaired), len(greedy))

    def test_anneal_finds_legal(self):
        prob = Problem(torus_adj(10, 10))
        best, code = prob.anneal(iters=40000, seed=1)
        self.assertIsNotNone(best)
        self.assertTrue(prob.legal(code))

    def test_patch_boundary_costs_more(self):
        # Free boundary: exact density on 6x6 patch exceeds torus density.
        size, code, _ = exact_min(patch_adj(6, 6), fix_first=False,
                                  ub_restarts=20)
        self.assertEqual(size, 10)
        self.assertGreater(Fraction(size, 36), Fraction(8, 36))


if __name__ == "__main__":
    unittest.main()
