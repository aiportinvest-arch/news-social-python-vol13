"""16장: 변동성 원뿔(F6)을 일 종가로 다시 그리고,
유동성(F5)·국면(F7)·상관(F8)을 자료 파일에서 센다."""
import json, math, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없습니다. 사이트 소스가"
          " 없으면 ch16/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
D = (Path(os.environ["AIPORT_ROOT"])
     / "site2/analysis_src/crypto/data")
def load(n):
    t = (D / f"{n}.json").read_text(encoding="utf-8")
    return json.loads(t)
def q(a, p):            # engine.js quantile
    s = sorted(a); h = (len(s) - 1) * p; i = int(h)
    if i + 1 >= len(s):
        return s[i]
    return s[i] + (s[i + 1] - s[i]) * (h - i)
def sd(x):
    m = sum(x) / len(x)
    return math.sqrt(sum((v - m) ** 2 for v in x)
                     / (len(x) - 1))

c = load("lab")["assets"]["BTC"]["c"]
lr = [math.log(c[i] / c[i - 1]) for i in range(1, len(c))]
print("F6 BTC 원뿔  5%  50%  95% 현재 순위 (창 수)")
for n in (7, 14, 30, 60, 90, 180, 365):
    if len(lr) <= n + 30:
        continue
    v = [sd(lr[i - n + 1:i + 1]) * math.sqrt(365)
         for i in range(n - 1, len(lr))]
    now = v[-1]; rank = sum(x < now for x in v) / len(v)
    qs = " ".join(f"{q(v, p):4.0%}" for p in (.05, .5, .95))
    print(f"  {n:3d}일 {qs} {now:4.0%} {rank:4.0%} ({len(v)})")

L = load("liquidity")["assets"]
cnt = {t: sum(a["tier"] == t for a in L.values())
       for t in "ABCD"}
def cut(x):
    return ("A" if x >= 5e8 else "B" if x >= 5e7
            else "C" if x >= 5e6 else "D")
odd = sum(cut(a["qv_med30"]) != a["tier"] for a in L.values())
print(f"\nF5 등급 {cnt}")
print(f"  거래대금 문턱과 다른 등급 {odd}개")
for k in ("BTC", "ETH"):
    a = L[k]
    print(f"  {k} 30일 중위 {a['qv_med30'] / 1e6:,.0f}백만$"
          f" ({a['qv_trend']:+.1%})")
    print(f"      영향 {a['amihud90']}"
          f" 테이커 {a['taker_buy30']:.1%}")

R, C = load("regime"), load("corr")
lab, ac = R["labels"], R["avg_corr_weekly"]
run = 0
while lab[-1 - run] == R["current"]:
    run += 1
print(f"\nF7 이번 주 {R['current']} {run}주째, 주 {len(lab)}개")
eth = C["rolling_vs_btc"]["ETH"]
for d in ("2022-05-08", "2022-05-15",
          "2024-01-07", "2024-01-14"):
    i, j = R["dates"].index(d), C["dates"].index(d)
    print(f"  {d} {lab[i]:<11} 평균 {ac[i]:.2f}"
          f"  ETH–BTC {eth[j]:.2f}")
sp = []                 # regime.html:36 급증 규칙
for i in range(4, len(ac)):
    if (ac[i] is not None and ac[i - 4] is not None
            and ac[i] - ac[i - 4] >= 0.15
            and (not sp or i - sp[-1] > 8)):
        sp.append(i)
st = sum((lab[i] or "").startswith("stormy") for i in sp)
print(f"  급증 {len(sp)}건 (stormy {st}건):")
print("   ", *[R["dates"][i] for i in sp])
for k in ("calm_up", "stormy_down", "normal_up"):
    m = R["stats"][k]["worst_30d_dd_median"]
    print(f"  {k:<11} 다음 30일 최악 낙폭 중앙값 {m:.1%}")

A = C["assets"]
for key in ("m90", "m365"):
    m = C[key]
    off = [m[i][j] for i in range(len(A))
           for j in range(i + 1, len(A)) if m[i][j] is not None]
    print(f"F8 {key}: {len(A)}개 평균 {sum(off) / len(off):.2f}"
          f" 최저 {min(off):.2f}")
