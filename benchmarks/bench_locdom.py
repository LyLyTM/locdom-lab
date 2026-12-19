"""Benchmark locdom-lab: 15 bang doi chieu bai bao arXiv:2612.23312.

Chay: python3 benchmarks/bench_locdom.py
"""
import random
import sys
import time
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from locdom_lab.core import (  # noqa: E402
    MODES, Problem, SQUARE_STEPS, best_pattern_repair, constraints,
    defect_D, exact_min, excess, is_code_direct, joint_obstruction,
    patch_adj, pattern_code, pattern_histogram, period_order, phase_words,
    seam_code, stabilizer_shifts, torus_adj,
)


def head(i, title):
    print(f"\n=== Bang {i}: {title} ===")


def main():
    t0 = time.time()

    head(1, "Hai mau toi uu S95/S190: histogram bai bao muc 2")
    for d in (95, 190):
        sizes, diffs, edges, viol = pattern_histogram(d)
        print(f"d={d}: |I| {dict(sorted(sizes.items()))}  "
              f"|symdiff| {dict(sorted(diffs.items()))}  "
              f"canh kiem {edges}  vi pham {viol}  "
              f"orders e/f/e+f {[period_order(s, d) for s in [(1,0),(0,1),(1,1)]]}  "
              f"stabilizer {stabilizer_shifts(d)}")

    head(2, "Phase words tren B7 + joint obstruction index 285")
    w95, w190 = phase_words(95), phase_words(190)
    det, rows = joint_obstruction()
    print(f"|words95|={len(w95)} |words190|={len(w190)} "
          f"giao={len(w95 & w190)} tong={len(w95) + len(w190)}")
    print(f"det={det}  rb khi ra=0: {sorted({rb for ra, rb in rows if ra == 0})}  "
          f"ra khi rb=0: {sorted({ra for ra, rb in rows if rb == 0})}  "
          f"ca hai 0: {any(ra == 0 and rb == 0 for ra, rb in rows)}")
    print(f"21*285/95 = {21 * 285 / 95:.1f} nhung M >= 64 (bai bao)")

    head(3, "Hitting-set formulation = dinh nghia (exhaustive 4x4, 4 mode)")
    adj = torus_adj(4, 4)
    for mode in MODES:
        prob = Problem(adj, mode)
        bad = 0
        legal_count = 0
        for mask in range(1 << 16):
            code = {v for v in range(16) if mask >> v & 1}
            legal_count += prob.legal(code)
            bad += prob.legal(code) != is_code_direct(adj, code, mode)
        print(f"{mode}: lech {bad}/65536  so code hop le {legal_count}")

    head(4, "Exact M(m,n) torus tam giac m,n=3..7 (mat do / excess)")
    print("m\\n " + " ".join(f"{n:>14}" for n in range(3, 8)))
    exact = {}
    for m in range(3, 8):
        cells = []
        for n in range(3, 8):
            k, code, nodes = exact_min(torus_adj(m, n), ub_restarts=30)
            exact[(m, n)] = k
            cells.append(f"{k} ({k/(m*n):.3f}/{float(excess(k, m, n)):+.2f})")
        print(f"{m}   " + " ".join(f"{c:>14}" for c in cells))

    head(5, "Exact theo mode: dom / lld / ld / id (mat phang: 13/57 ld, 1/4 id)")
    for s in (4, 5, 6):
        row = []
        for mode in MODES:
            k, _, nodes = exact_min(torus_adj(s, s), mode, ub_restarts=20)
            row.append(f"{mode}={k} ({k/s/s:.3f})")
        print(f"{s}x{s}: " + "  ".join(row))
    print(f"moc mat phang: dom>=1/7={1/7:.4f} lld=21/95={21/95:.4f} "
          f"ld=13/57={13/57:.4f} id=1/4=0.2500")

    head(6, "Luoi vuong (4-neighbour) vs tam giac, exact s=4..7")
    for s in range(4, 8):
        ks, _, _ = exact_min(torus_adj(s, s, steps=SQUARE_STEPS),
                             ub_restarts=20)
        kt = exact.get((s, s))
        if kt is None:
            kt, _, _ = exact_min(torus_adj(s, s), ub_restarts=20)
        print(f"{s}x{s}: vuong {ks} ({ks/s/s:.4f})  tam giac {kt} ({kt/s/s:.4f})")

    head(7, "Heuristic s=8..40: greedy / pattern+repair / SA / seam")
    for s in (8, 10, 12, 15, 20, 30, 40):
        prob = Problem(torus_adj(s, s))
        greedy = min((prob.greedy(random.Random(seed))
                      for seed in range(20)), key=len)
        pat = best_pattern_repair(s, s)
        sa = min(prob.anneal(60000, seed)[0] or 10 ** 9 for seed in range(3))
        seam = seam_code(s, s)
        f = lambda k: f"{k} ({k/s/s:.4f})"  # noqa: E731
        print(f"{s}x{s}: greedy {f(len(greedy))}  pattern {f(len(pat))}  "
              f"SA {f(sa)}  seam {f(len(seam))}  "
              f"excess pattern {float(excess(len(pat), s, s)):+.1f}")

    head(8, "Seam construction: excess/D theo L (can tren bai bao 2D)")
    for L in (10, 20, 40, 94, 95, 96, 190):
        code = seam_code(L, L)
        D = defect_D(L, L)
        ex = excess(len(code), L, L)
        ratio = f"{float(ex) / D:.3f}" if D else "-"
        print(f"L={L}: |C|={len(code)} dens={len(code)/L/L:.4f} "
              f"excess={float(ex):.1f} D={D} excess/D={ratio} "
              f"hop le {is_code_direct(torus_adj(L, L), code)}")
    for m, n in [(96, 95), (95, 96), (10, 95), (190, 95), (95, 190)]:
        code = seam_code(m, n)
        print(f"{m}x{n}: |C|={len(code)} excess={float(excess(len(code), m, n)):.1f} "
              f"D={defect_D(m, n)}")

    head(9, "Pattern projection tho: vi pham + gia repair theo s")
    for s in (10, 15, 20, 30, 40, 95):
        prob = Problem(torus_adj(s, s))
        raw = pattern_code(s, s)
        repaired = best_pattern_repair(s, s) if s < 95 else raw
        print(f"{s}x{s}: |proj|={len(raw)} ({len(raw)/s/s:.4f}) "
              f"vi pham={prob.violations(raw)}  sau repair={len(repaired)} "
              f"({len(repaired)/s/s:.4f})")

    head(10, "Code ngau nhien: P(hop le) theo p, torus 20x20")
    prob = Problem(torus_adj(20, 20))
    rng = random.Random(42)
    for p in (0.2211, 0.25, 0.30, 0.35, 0.40, 0.50):
        ok = 0
        trials = 200
        for _ in range(trials):
            code = {v for v in range(400) if rng.random() < p}
            ok += prob.legal(code)
        print(f"p={p:.4f}: P(hop le)={ok}/{trials}")

    head(11, "Tinh thiet yeu cua sensor trong mau P95 tren torus 95x95")
    prob = Problem(torus_adj(95, 95))
    code = pattern_code(95, 95)
    cnt = prob.counts(code)
    critical = sum(1 for v in code
                   if any(cnt[i] == 1 for i in prob.vinc[v]))
    tight = sum(1 for x in cnt if x == 1)
    print(f"|C|={len(code)} sensor thiet yeu {critical}/{len(code)}  "
          f"constraint chat (count=1) {tight}/{len(cnt)}  "
          f"count TB {sum(cnt)/len(cnt):.2f} max {max(cnt)}")
    # Swap mot sensor sang o ke: con hop le khong? (mau 200 sensor)
    rng = random.Random(1)
    adj = torus_adj(95, 95)
    swap_ok = swap_tot = 0
    for v in rng.sample(sorted(code), 200):
        for w in adj[v]:
            if w not in code:
                swap_tot += 1
                swap_ok += prob.legal((code - {v}) | {w})
    print(f"swap 1 sensor sang o ke con hop le: {swap_ok}/{swap_tot}")

    head(12, "Bien tu do (patch) vs torus: gia cua bien")
    for s in (5, 6, 7):
        kp, _, _ = exact_min(patch_adj(s, s), fix_first=False,
                             ub_restarts=20)
        print(f"{s}x{s}: patch exact {kp} ({kp/s/s:.4f})  "
              f"torus exact {exact[(s, s)]} ({exact[(s, s)]/s/s:.4f})")
    for s in (10, 15, 20):
        prob = Problem(patch_adj(s, s))
        greedy = min((prob.greedy(random.Random(seed))
                      for seed in range(20)), key=len)
        pat = prob.repair_prune(pattern_code(s, s))
        print(f"{s}x{s}: patch greedy {len(greedy)} ({len(greedy)/s/s:.4f})  "
              f"pattern+repair {len(pat)} ({len(pat)/s/s:.4f})")

    head(13, "Oracle scaling: constraint / node B&B / can duoi phan so")
    for s in (5, 6, 7, 10, 20):
        adj = torus_adj(s, s)
        cons = constraints(adj, "lld")
        sizes = [len(c) for c in cons]
        lb = Problem(adj).fractional_packing_lb()
        line = (f"{s}x{s}: N={s*s} cons={len(cons)} "
                f"size min/TB/max={min(sizes)}/{sum(sizes)/len(sizes):.1f}/{max(sizes)} "
                f"fracLB={lb:.2f} (21N/95={21*s*s/95:.2f})")
        if s <= 7:
            k, _, nodes = exact_min(adj, ub_restarts=30)
            line += f"  exact={k} nodes={nodes}"
        print(line)

    head(14, "Can duoi co dien vs 21/95")
    print(f"1/7 (domination thuan)      = {1/7:.4f}")
    print(f"2/11 (Herva et al. duoi)    = {2/11:.4f}")
    print(f"21/95 (ket qua moi)         = {21/95:.4f}")
    print(f"2/9 (Herva et al. tren cu)  = {2/9:.4f}")
    print(f"exact 6x6 = {exact[(6,6)]}/36 = {exact[(6,6)]/36:.4f}  "
          f"exact 7x7 = {exact[(7,7)]}/49 = {exact[(7,7)]/49:.4f}")

    head(15, "Excess hinh chu nhat: exact (m=5) va heuristic/D")
    for n in range(3, 13):
        if n <= 7:
            k = exact[(5, n)]
            print(f"5x{n}: exact {k} dens={k/(5*n):.4f} "
                  f"excess={float(excess(k, 5, n)):+.2f} D={defect_D(5, n)}")
        else:
            pat = best_pattern_repair(5, n)
            print(f"5x{n}: pattern+repair {len(pat)} dens={len(pat)/(5*n):.4f} "
                  f"excess={float(excess(len(pat), 5, n)):+.2f} D={defect_D(5, n)}")
    for m, n in [(20, 30), (30, 20), (40, 17), (17, 40)]:
        pat = best_pattern_repair(m, n)
        ex = float(excess(len(pat), m, n))
        print(f"{m}x{n}: pattern+repair {len(pat)} dens={len(pat)/(m*n):.4f} "
              f"excess={ex:+.1f} D={defect_D(m, n)} excess/D={ex/defect_D(m, n):.3f}")

    print(f"\nTong thoi gian: {time.time() - t0:.1f} giay")


if __name__ == "__main__":
    main()
