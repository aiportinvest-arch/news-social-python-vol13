"""13장: 지수 위험 표(risk.json)를 공개 일 종가(lab.json)로 다시 재어 대조한다."""
import json, math, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없습니다. 사이트 소스가 없으면 "
          "ch13/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
D = Path(os.environ["AIPORT_ROOT"]) / "site2/analysis_src/securities/data/index"
load = lambda n: json.loads((D / f"{n}.json").read_text(encoding="utf-8"))
meta, risk, lab, dd, uw = (load(n) for n in
                           ("meta", "risk", "lab", "drawdowns", "underwater"))
ANN = meta["ann"]                      # 252 거래일
print("기준일", meta["asof"], "| 연율화", ANN, "| lab", len(lab["dates"]), "일")

def vol(c, n):                         # 일 로그수익률 표준편차(n−1) × √252
    r = [math.log(c[i] / c[i - 1]) for i in range(len(c) - n, len(c))]
    m = sum(r) / n
    return math.sqrt(sum((x - m) ** 2 for x in r) / (n - 1) * ANN)

def q(xs, p):                          # engine.js quantile 과 같은 선형 보간
    s = sorted(xs); h = (len(s) - 1) * p; i = int(h)
    return s[i] + (s[i + 1] - s[i]) * (h - i) if i + 1 < len(s) else s[i]

print("\n지수        21일  63일 252일  1년수익  (다시 잰 값, %)")
gap = 0.0
for k, a in lab["assets"].items():
    c = [None] * a["start"] + a["c"]
    R = risk["assets"][k]
    mine = (vol(c, 21), vol(c, 63), vol(c, 252), c[-1] / c[-253] - 1)
    site = (R["vol30"], R["vol90"], R["vol365"], R["ret1y"])
    gap = max(gap, *(abs(m - s) for m, s in zip(mine, site)))
    print(f"{k:<10}" + "".join(f"{m*100:6.1f}" for m in mine[:3])
          + f"{mine[3]*100:+8.1f}")
print(f"risk.json 과 가장 큰 차이: {gap*100:.3f}%p")

k = meta["ref"]
print(f"\n{k} 가장 깊었던 낙폭 다섯 번 (drawdowns.json)")
for e in dd["assets"][k]:
    need = 1 / (1 + e["depth"]) - 1    # 고점까지 되돌아가는 데 필요한 상승
    print(f" {e['peak']}→{e['trough']} {e['depth']*100:6.1f}%"
          f" 물속 {e['days_under']:>4}일 필요 {need*100:+.1f}%")
print(" k3(가장 긴 물속) =", max(e["days_under"] for e in dd["assets"][k]))

print(f"\n{k} 주별 고점 대비 거리 (underwater.json)")
for d in ("2022-09-30", "2023-03-03", "2023-03-10", "2023-04-14"):
    print(f" {d} {uw['series'][k][uw['dates'].index(d)]*100:6.1f}%")

print("\n순위 패널 방식(risk.html 28~31줄), 마지막 날")
for k in ("KOSDAQ150", "KOSPI200", "KTB"):
    c = lab["assets"][k]["c"]
    print(f" {k:<10} 변동성(30개) {vol(c, 30)*100:5.1f}%"
          f"  1년 창 낙폭 {(c[-1] / max(c[-252:]) - 1)*100:6.1f}%")

eps = [e for a in dd["assets"].values() for e in a if e["depth"] <= -0.3]
rec = [e["recovery_days"] for e in eps if e["recovery_days"] is not None]
print(f"\n회복 패널: 30% 이상 낙폭 {len(eps)}번,"
      f" 미회복 {(len(eps) - len(rec)) / len(eps)*100:.0f}%,"
      f" 중앙값 {round(q(rec, 0.5))}거래일")
print(" 막대 경계(거래일):",
      [max(1, round(n * ANN / 365)) for n in (90, 180, 365, 730, 1460)])

k = meta["ref"]; c = lab["assets"][k]["c"]
r = [c[i] / c[i - 1] - 1 for i in range(1, len(c))]
print(f"\n{k} VaR95 최근 {len(r)}개 {q(r, 0.05)*100:.2f}%"
      f" / 전 기간 {risk['assets'][k]['var95']*100:.2f}%")
