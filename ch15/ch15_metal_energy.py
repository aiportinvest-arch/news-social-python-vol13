"""15장: 금속·에너지·곡물의 위험 표와 낙폭(D1·D2)을
자료 파일에서 다시 읽고, 화면 문장의 숫자를 다시 센다."""
import json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없습니다. 사이트 소스가 없으면 "
          "ch15/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
D = (Path(os.environ["AIPORT_ROOT"])
     / "site2/analysis_src/commodities/data")
def load(s, n):
    t = (D / s / f"{n}.json").read_text(encoding="utf-8")
    return json.loads(t)
BR = {"KODEX": "A", "TIGER": "B", "RISE": "D"}
def nm(k):              # 운용사 상표 대신 기호(그림과 같은 표기)
    for b, x in BR.items():
        if k.startswith(b):
            return f"{k[len(b):]}({x})"
    return k
def js_round(x):        # 자바스크립트 Math.round: .5 는 위로
    return int(x + 0.5)
def quantile(a, q):     # engine.js 7줄
    s = sorted(a); p = (len(s) - 1) * q; i = int(p)
    if i + 1 >= len(s):
        return s[i]
    return s[i] + (s[i + 1] - s[i]) * (p - i)

meta = load("cm_metal", "meta")
R = load("cm_metal", "risk")["assets"]
DD = load("cm_metal", "drawdowns")["assets"]
print(f"금속 {meta['asof']}, {len(meta['assets'])}계열,"
      f" ann {meta['ann']}, {meta['calendar']}")
print("계열          1년 변동성 최대 낙폭")
for k in ("GOLD", "KODEXSilverF", "RISEPalladiumF",
          "KODEXCopperF"):
    print(f"{nm(k):<14}{R[k]['vol365']:9.2%} {R[k]['mdd']:8.1%}")
    for e in DD[k]:
        if e["trough"].startswith("2020-03"):
            print(f"  2020: {e['depth']:.0%} {e['peak']}→"
                  f"{e['trough']} 회복 {e['recovery_days']}일")
print(f"GOLD 다섯째 낙폭 {DD['GOLD'][-1]['depth']:.1%}")
print(f"GOLD vol365×100 = {R['GOLD']['vol365'] * 100!r}")

y1 = [a["ret1y"] for a in R.values() if a["ret1y"] is not None]
print(f"\n패널 02: {len(y1)}개 중 {sum(x < 0 for x in y1)}개 손실")
eps = [e for a in DD.values() for e in a if e["depth"] <= -0.3]
rec = [e["recovery_days"] for e in eps
       if e["recovery_days"] is not None]
med = quantile(rec, 0.5)
nr = (len(eps) - len(rec)) / len(eps)
print(f"회복 패널: {len(eps)}번, 미회복 {nr:.0%}, 중앙값 {med}")
print(f"  Math.round {js_round(med)} / 파이썬 round {round(med)}")

E = load("cm_energy", "risk")["assets"]
w = load("cm_energy", "drawdowns")["assets"]["KODEXWTI"][0]
o = E["KODEXWTI"]
print(f"\n원유 선물 ETF: 1년 변동성 {o['vol365']:.1%},"
      f" 최대 낙폭 {o['mdd']:.1%}")
print(f"  {w['peak']}→{w['trough']} ({w['to_trough_days']}일),"
      f" 회복 {w['recovered']}({w['recovery_days']}일)")
print(f"  최악의 날 {o['worst_day']:.1%} {o['worst_day_date']}")
g = load("cm_grain", "drawdowns")["assets"]["KODEXGrains3F"][0]
print(f"곡물 3종 ETF: {g['depth']:.1%} {g['peak']}→{g['trough']}")

L = load("cm_energy", "lab")
print("\n504거래일 중 전날과 같은 값 · 변동성 21일 · 1년")
for k in ("KODEXWTI", "DIESEL", "KAU", "KOC"):
    c = L["assets"][k]["c"]
    z = sum(c[i] == c[i - 1] for i in range(1, len(c)))
    print(f"{nm(k):<8}{z:4d}일  {E[k]['vol30']:6.1%}"
          f"  {E[k]['vol365']:6.1%}")
c, d = L["assets"]["DIESEL"]["c"], L["dates"]
ch = sorted((c[i] / c[i - 1] - 1, d[i])
            for i in range(len(c) - 252, len(c)))
print(f"DIESEL 최근 252일: 최고 {ch[-1][0]:+.1%} {ch[-1][1]},"
      f" 최저 {ch[0][0]:+.1%}")
