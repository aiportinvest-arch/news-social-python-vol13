# A3 조건 사건 스캐너의 run()을 파이썬으로 옮긴다.
# 읽는 파일: research/assets/market_data.js, reel_data.js
import os, sys, json
from pathlib import Path
from statistics import median

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch10/out/ 의"
          " 출력 파일을 읽으면 된다.")
    sys.exit(2)
A = (Path(os.environ["AIPORT_ROOT"])
     / "site2/analysis_src/research/assets")

def load_js(name, var):   # "window.MK={...};"
    t = (A / name).read_text(encoding="utf8")
    t = t[t.index(var + "=") + len(var) + 1:]
    return json.loads(t.rstrip(" ;\n"))

MK = load_js("market_data.js", "window.MK")
RL = load_js("reel_data.js", "window.RL")

def series(key):          # watch.js W.series
    if key.startswith("px:"):
        return {"d": RL["dates"],
                "v": RL["px"][key[3:]], "kind": "idx"}
    k = key[2:]
    kind = {"tnx": "yld", "vix": "lvl"}.get(k, "idx")
    return {"d": MK["long"]["dates"],
            "v": MK["long"]["s"][k], "kind": kind}

def diff(S, a, z):        # 지수 %, 금리 bp, 수준 pt
    if a is None or z is None: return None
    if S["kind"] == "idx": return (z / a - 1) * 100
    if S["kind"] == "yld": return (z - a) * 100
    return z - a

def chg(S, n, e):         # watch.js:22 W.chg
    b = e - n
    if b < 0: return None
    while b > 0 and S["v"][b] is None: b -= 1
    return diff(S, S["v"][b], S["v"][e])

def hit(S, x, k, i, up):
    v = chg(S, k, i)
    return v is not None and (v >= x if up else v <= x)

def scan(S, x, k, gap, up):   # triggerscan.html:37-39
    out, last = [], -10**9
    for i in range(max(1, k), len(S["d"])):
        first = hit(S, x, k, i, up) \
            and not hit(S, x, k, i - 1, up)
        if first and i - last >= gap:
            out.append(i); last = i
    return out

def decluster(S, x, k, gap, up):   # range_engine.py:100
    out = []
    for i in range(max(1, k), len(S["d"])):
        if hit(S, x, k, i, up) and \
                (not out or i - out[-1] >= gap):
            out.append(i)
    return out

def after(S2, d, w):      # 조건일 종가 → w거래일 뒤
    D = S2["d"]
    if d < D[0] or d > D[-1]: return None
    i = next(j for j, x in enumerate(D) if x >= d)
    if i + w >= len(D): return None
    return diff(S2, S2["v"][i], S2["v"][i + w])

def report(title, src, x, up=False):
    S = series(src); h = scan(S, x, 5, 20, up)
    days = [S["d"][i] for i in h]
    print(f"[{title}] {len(h)}번")
    for j in range(0, len(days), 5):
        print("  " + " ".join(days[j:j + 5]))
    for key in ("L:spx", "L:tnx", "L:usdkrw"):
        S2 = series(key)
        v = [after(S2, d, 20) for d in days]
        v = [r for r in v if r is not None]
        u = "bp" if S2["kind"] == "yld" else "%"
        up_ = sum(r > 0 for r in v) / len(v)
        print(f"  {key[2:]:6s} n={len(v):2d}"
              f" 중앙 {median(v):+.1f}{u}"
              f" 오름 {up_:.0%} 최악 {min(v):+.1f}{u}")
    return S, h

report("원유(1년) 5일 -8% 이하", "px:oil", -8)
S, h = report("S&P 500 5일 -8% 이하", "L:spx", -8)
d2 = decluster(S, -8, 5, 20, False)
print("decluster 방식:", len(d2), "번")
print("간격 5:", len(scan(S, -8, 5, 5, False)), "번")
t20 = [i for i in range(5, len(S["d"]))
       if S["d"][i][:4] == "2020" and hit(S, -8, 5, i, False)]
print("2020년 참인 날", len(t20), "일 · 고른 날",
      [S["d"][i] for i in h if i in t20])
