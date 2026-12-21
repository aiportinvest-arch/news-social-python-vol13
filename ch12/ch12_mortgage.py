# C1 대출 상환·DSR·한도: property/assets/engine/kr.js 의
# amortizeKr·dsr·maxLoanByDsr·maxLoan 을 옮겨 규칙 파일로 계산.
import os, sys, json
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch12/out/ 의"
          " 출력 파일을 읽으면 된다.")
    sys.exit(2)
P = (Path(os.environ["AIPORT_ROOT"])
     / "site2/analysis_src/property/assets")
rd = lambda f: json.loads((P / f).read_text(encoding="utf8"))
R = {k: o["v"] for k, o in
     rd("engine/rules_kr.json")["values"].items()}
mr = rd("data/kr_ecos.json")["series"]["mortgage_rate_new"]

def payment(L, r, n):
    i = r / 1200
    return L / n if i == 0 else L * i / (1 - (1 + i) ** -n)

def solve(fn, target, lo, hi, tol=.01):   # 이분법
    flo = fn(lo) - target
    if flo * (fn(hi) - target) > 0: return None
    while hi - lo > tol:
        mid = (lo + hi) / 2; f = fn(mid) - target
        if f * flo <= 0: hi = mid
        else: lo, flo = mid, f
    return (lo + hi) / 2

def grad_end(L, i, n, P0, s):   # 체증식: 끝 잔액
    b = L
    for m in range(n): b = b * (1 + i) - P0 * (1 + s) ** (m // 12)
    return b

def amortize(L, r, n, kind="annuity", g=12, s=.04):
    i, rows, bal, cum = r / 1200, [], L, 0.0
    if kind == "principal": pays = [None] * n
    elif kind == "grace":
        M = payment(L, r, n - g)
        pays = [0] * g + [M] * (n - g)       # 0 = 이자만
    elif kind == "graduated":
        P0 = solve(lambda p: grad_end(L, i, n, p, s), 0, 0, L,
                   1e-6)
        pays = [P0 * (1 + s) ** (m // 12) for m in range(n)]
    else: pays = [payment(L, r, n)] * n
    for p in pays:
        it = bal * i
        if p is None: p = L / n + it
        elif p == 0: p = it
        pr = min(p - it, bal); bal -= pr; cum += it
        rows.append((p, bal, cum))
    return rows

def first_year(L, r, yrs, st):   # dsr(): 첫 12달 합
    return sum(p for p, _, _ in amortize(L, r + st, yrs * 12)[:12])

def max_by_dsr(inc, r, yrs, st, lim):   # maxLoanByDsr
    return solve(lambda L: first_year(L, r, yrs, st),
                 inc * lim / 100, 0, 5e10, 1) or 0

def max_loan(price, regulated, metro):   # maxLoan
    ltv = R["loanLtvPct"]["regulated" if regulated
                          else "nonRegulated"]
    cap = float("inf")
    if metro or regulated:
        cap = next(v for hi, v in R["loanMetroCap"]
                   if hi is None or price <= hi)
    return ltv, price * ltv / 100, cap

man = lambda w: f"{w / 1e4:,.0f}만"
st = R["stressRatePct"]["metroRegulated"]
lim = R["dsrLimitPct"]["bank"]
print("LTV", R["loanLtvPct"], "\n스트레스", R["stressRatePct"],
      "· DSR", R["dsrLimitPct"])
print(f"금리 칸 처음 값 {mr['last']}% ({mr['asof']})")
print("시세 8억 · 수도권·규제 · 소득 9,000만 · 30년")
ltv, by_ltv, cap = max_loan(8e8, True, True)
print(f"  LTV {ltv}% {man(by_ltv)} · 가격 구간 {man(cap)}")
for L, r in ((4e8, mr["last"]), (3e8, 4.00), (3e8, 4.25)):
    p = amortize(L, r, 360)
    dm = max_by_dsr(9e7, r, 30, st, lim)
    d = first_year(L, r, 30, st) / 9e7 * 100
    print(f"  {man(L)} {r:.2f}%: 첫 달 {p[0][0]:,.0f}원"
          f" · 이자 {man(p[-1][2])}\n    DSR {d:.1f}%"
          f" · DSR 한도 {man(dm)}")
base = payment(3e8, 4.25, 360)
print("사다리(3억, 4.25% 대비):", " ".join(
    f"{r:.2f}:{payment(3e8, r, 360) - base:+,.0f}"
    for r in (4.0, 4.5, 5.0, 5.75)))
print("상환 방식(3억·4.25%): 첫 달 / 끝 달 / 총 이자(만)")
for k in ("annuity", "principal", "grace", "graduated"):
    rows = amortize(3e8, 4.25, 360, k)
    print(f"  {k:10s} {rows[0][0] / 1e4:6.1f}"
          f" {rows[-1][0] / 1e4:6.1f} {rows[-1][2] / 1e4:7,.0f}")
