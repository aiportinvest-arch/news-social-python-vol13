# 6장: 국면 대시보드의 네 기준(regime_series.py)을 저장된 월별 판정(out/analysis_regime_series.json)으로 다시 읽는다.
#  ① 기준 간 교차 점검(60.2·92.7·83.8%)을 다시 계산  ② 최근 24개월 중 S-RATE(후행)와 선행 기준이 갈린 달
#  ③ 2024년 8월(E15)의 다섯 이름표와 VIX 의 세 가지 읽기
import os, sys, csv, json, statistics as st
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch06/out/ 의 출력 파일을 읽으면 된다."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
R = json.load(open(ROOT / "out" / "analysis_regime_series.json", encoding="utf8")); M = R["months"]
print(f"월별 판정 {len(M)}개월 ({M[0]['m']} ~ {M[-1]['m']}) · 배치 시각 {R['asof'][:16]}")

norm = lambda x: "수축" if "수축" in x else "확장"          # regime_series.py:60 과 같은 묶기
for el, name in (("rate", "금리 국면"), ("vol", "변동성"), ("cycle", "경기")):
    a = [(r["fred"][el], r["lead"][el]) for r in M]
    ag = sum(1 for x, y in a if (norm(x) == norm(y) if el == "cycle" else x == y))
    print(f"  {name:<6} 일치 {ag}/{len(a)} = {ag / len(a) * 100:.1f}%  (저장값 {R['cross'][el]['agree_pct']}%)")

diff = {}
for r in M[-24:]:
    for el in ("rate", "vol", "cycle"):
        if r["fred"][el] != r["lead"][el]: diff.setdefault(el, []).append(r["m"][2:])
n = len({m for v in diff.values() for m in v})
print(f"\n② 최근 24개월 중 두 기준이 다른 달: {n}개월 (저장된 diverge_recent 는 그중 마지막 {len(R['diverge_recent'])}개월)")
for el, ms in diff.items(): print(f"  {el:<5} {len(ms):>2}개월: {' '.join(ms)}")
first = next(r["m"] for r in M if r["fred"]["rate"] == "인상기" and r["m"] >= "2026-01")
lead1 = next(r["m"] for r in M if r["lead"]["rate"] == "인상기" and r["m"] >= "2026-01")
print(f"  2026년 첫 '인상기': 선행 {lead1}, S-RATE {first}")

print("\n③ 2024-08 의 이름표")
a8 = next(r for r in M if r["m"] == "2024-08")
for k, lab in (("fred", "S-RATE(후행)"), ("lead", "선행 판단"), ("kr", "통계청·한국은행")):
    print(f"  {lab:<10} {a8[k]['rate']} · {a8[k]['vol']} · {a8[k]['cycle']}")
print(f"  리서치(위험 선호) {a8['rsch']['vol']} (지수 {a8['risk_index']})")
vix = {}
for row in csv.DictReader(open(ROOT / "analysis_data" / "raw_static" / "fred_VIXCLS.csv", encoding="utf8")):
    try: vix[row["observation_date"]] = float(row["VIXCLS"])
    except ValueError: pass
days = sorted(d for d in vix if d <= "2024-08-31")
print(f"  VIX 사건일 2024-08-05 {vix['2024-08-05']:.2f} · 월말({days[-1]}) {vix[days[-1]]:.2f} · 월말 20거래일 평균 {st.mean(vix[d] for d in days[-20:]):.2f}")
print(f"  8월 중 VIX 20 이상인 날: {sum(1 for d in days if d >= '2024-08-01' and vix[d] >= 20)}일 / {sum(1 for d in days if d >= '2024-08-01')}거래일")
