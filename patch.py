#!/usr/bin/env python3
"""Regenerate the AkramDevMcpe-1 evidence files from detochenko's PR #314132 files."""
import sys

d = sys.argv[1] if len(sys.argv) > 1 else '/tmp/src'

RUN_NOTE = """Submission note (AkramDevMcpe-1): this is a modified copy, under Apache-2.0, of detochenko's PR #314132 at commit
8f98c92b5ebb057cd076af5da7917008645920a7 (which builds on #324848, #327094, #307077 and the idea of #332512).
The only code change is in Part L section 4: the decimal logarithm floor now compares exact rationals directly with the
mpmath interval, instead of converting one endpoint through ambient 15-digit precision. The interval and claim are unchanged.

"""

README_NOTE = """## Submission note for `AkramDevMcpe-1`

This folder is a modified copy, under Apache-2.0, of detochenko's PR
[#314132](https://github.com/lefttosolve2/open-math-agents/pull/314132) at commit
`8f98c92b5ebb057cd076af5da7917008645920a7`. That revision already builds on
magnusbjorklof's #324848, tanaeem-moosa's #327094, vladimir23904-afk's #307077,
and the right-resolving-copy idea credited to Cameron-Lyons's #332512 and
RickyDash. All proof text, bounds, and attribution below belong to that work.

**Only code change.** In Part L section 4, the lower logarithm floor now compares
exact rational multiples of $10^{-8}$ directly with the `mpmath.iv` interval
`lg`. The source revision instead converted `lg.a` through `mpmath.mpf` at the
ambient default precision (15 decimal digits) before taking its binary fraction.
That conversion can round upward by about $2\\cdot10^{-17}$. The direct interval
comparison removes this inherited rounding weakness. The printed interval and
claim do not change.

**Local replay of this exact file.** Python 3.12.3, NumPy 2.2.6, mpmath 1.3.0,
one thread. Part L finished in 100.7 s with the reference fingerprint
`d353792f0659bd2d12a3860f12f8cf9a`; the full program finished in 236.3 s and
printed `{"interval": ["0.46493532", "0.46493970"]}`. The official exact-rational
claim check passes, with output inside the claim
`[0.464935, 0.4649398]`. The GitHub `physics-check` on the source commit
`8f98c92` also passed in 258 s. The exact entropy remains open.

"""

r = open(f'{d}/run.py', encoding='utf-8').read()
anchor = "its part U and part L correspond to the two parts below, which share no code. main() at the end runs part L, then part U.\n\nPart U, upper bound"
assert r.count(anchor) == 1
r = r.replace(anchor, "its part U and part L correspond to the two parts below, which share no code. main() at the end runs part L, then part U.\n\n" + RUN_NOTE + "Part U, upper bound")

old_code = """    man, ex = mpmath.mpf(lg.a).man_exp      # exact binary value of the lower end
    lo = Fraction(int(man))*Fraction(2)**int(ex)
    k8 = int(lo*10**8)                      # floor, since lo > 0
    if not (k8 > 0 and Fraction(k8, 10**8) <= lo): raise SystemExit('FAIL: rounding')
"""
new_code = """    # Floor the interval lower end directly in mpmath interval arithmetic.
    # The float guess is only a starting point; the loops and final
    # comparison fail closed.  (Do not convert lg.a through mpmath.mpf:
    # that uses the ambient 15-digit precision and can round it upward.)
    k8 = int(float(mpmath.mpf(lg.a)) * 10**8)
    while not ((mpmath.iv.mpf(k8) / 10**8 <= lg) is True):
        k8 -= 1
    while (mpmath.iv.mpf(k8 + 1) / 10**8 <= lg) is True:
        k8 += 1
    if not (k8 > 0 and (mpmath.iv.mpf(k8) / 10**8 <= lg) is True):
        raise SystemExit('FAIL: rounding')
"""
assert r.count(old_code) == 1
r = r.replace(old_code, new_code)
open(f'{d}/run.py', 'w', encoding='utf-8').write(r)

m = open(f'{d}/README.md', encoding='utf-8').read()
assert m.count("## This version\n") == 1
m = m.replace("## This version\n", README_NOTE + "## This version\n")
open(f'{d}/README.md', 'w', encoding='utf-8').write(m)
print("patched OK")
