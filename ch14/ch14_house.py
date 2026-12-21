"""14장: 금리 뒤 집값(A9), 지도 충격파(A10),
지역 지표(C2·C3)를 자료 파일에서 다시 잰다."""
import json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없습니다. 사이트 소스가 없으면 "
          "ch14/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
A = Path(os.environ["AIPORT_ROOT"]) / "site2/analysis_src"
def load(rel):          # JSON 또는 window.X = {...} 꼴
    t = (A / rel).read_text(encoding="utf-8")
    return json.loads(t[t.index("{"): t.rindex("}") + 1])
K = load("research/assets/site_data.js")["house_kr"]
rate = K["mort"]

def pairs(v, w):        # housecycle.html 32줄
    out = []
    for i in range(w, len(v) - w):
        r0, r1, p0, p1 = rate[i - w], rate[i], v[i], v[i + w]
        if None not in (r0, r1, p0, p1):
            out.append((r1 - r0, (p1 / p0 - 1) * 100))
    return out

def fit(P):             # housecycle.html 33줄
    n = len(P)
    mx = sum(x for x, _ in P) / n
    my = sum(y for _, y in P) / n
    sxy = sum((x - mx) * (y - my) for x, y in P)
    sxx = sum((x - mx) ** 2 for x, _ in P)
    syy = sum((y - my) ** 2 for _, y in P)
    b = sxy / sxx
    return b, sxy * sxy / (sxx * syy), n, my - b * mx

print(f"A9 {K['m'][0]}~{K['m'][-1]}, {len(K['m'])}개월")
print("지역   6개월 기울기·설명력  12개월 기울기·설명력")
for reg in ("서울", "경기", "인천", "부산", "강원"):
    a, b = (fit(pairs(K["reg"][reg], w)) for w in (6, 12))
    print(f"{reg}  {a[0]:+5.1f}% {a[1]:4.0%} n={a[2]}"
          f"   {b[0]:+5.1f}% {b[1]:4.0%} n={b[2]}")
P = pairs(K["reg"]["서울"], 12)
xs = [x for x, _ in P]
up = sum(y > 0 for _, y in P)
print(f"서울 12개월: 금리 변화 {min(xs):+.2f}~{max(xs):+.2f}%p")
print(f"  절편 {fit(P)[3]:+.1f}%, 집값 오른 점 {up}/{len(P)}")
pos = sum(fit(pairs(v, 12))[0] > 0 for v in K["reg"].values())
print(f"12개월 기울기 양수 지역 {pos}/{len(K['reg'])}")

RL = load("research/assets/reel_data.js")
def pti(g, bp):         # mapshock.html 19·21·33줄
    i = (RL["kmort0"] + bp / 100) / 100 / 12
    base = 3e8 * (1 + g["c12"] / 100)
    pay = base * i / (1 - (1 + i) ** -360)
    return pay * 12 / 84e6 * 100
G = {x["n"]: x for x in RL["krreg"]}
print(f"\nA10 기준 {RL['kmort0']}%  평균  서울 변화  제주 변화")
for bp in (-100, 75, -175):
    avg = sum(pti(x, bp) for x in G.values()) / len(G)
    d = [pti(G[n], bp) - pti(G[n], 0) for n in ("서울", "제주")]
    print(f"{bp:+5d}bp  {avg:5.1f}%  {d[0]:+.2f}%p  {d[1]:+.2f}%p")

R = load("property/assets/data/kr_rone.json")
def ser(tab, rid):      # common_kr.js 63~70줄
    T = R["tables"][tab]
    k = next(k for k in T["series"]
             if k.split("|")[0] == rid)
    v = T["series"][k]
    i = max(j for j, x in enumerate(v) if x is not None)
    return T["months"], v, i
def yoy(v, i):
    return (v[i] / v[i - 12] - 1) * 100
print("\nC2  매매1년  전세1년 전세가율  E11 앞   E11 뒤")
for name, rid in (("전국", "500001"), ("서울", "500008"),
                  ("경기", "500009"), ("부산", "500011")):
    m, s, i = ser("sale_index", rid)
    _, j, k = ser("jeonse_index", rid)
    _, jr, n = ser("jeonse_ratio", rid)
    g = lambda a, b: (s[m.index(b)] / s[m.index(a)] - 1) * 100
    print(f"{name} {yoy(s, i):+7.2f} {yoy(j, k):+7.2f} {jr[n]:6.1f}"
          f"  {g('202210', '202212'):+6.2f}  {g('202212', '202306'):+6.2f}")
m, s, i = ser("sale_index", "500008")  # market-board.html 48~49줄
now = 5e8 * s[i] / s[m.index("202301")]
print(f"C3 서울 2023-01 5억 → {now / 1e4:,.0f}만"
      f" ({(now / 5e8 - 1) * 100:+.2f}%)")
