# B10 수익률 곡선 시간별: bnd_curve.html frame()의
# 기울기·백분위·수준·국면을 curve.json 에서 다시 읽는다.
import os, sys, json
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch12/out/ 의"
          " 출력 파일을 읽으면 된다.")
    sys.exit(2)
C = json.loads((Path(os.environ["AIPORT_ROOT"])
                / "site2/analysis_src/securities"
                / "data/bond/curve.json")
               .read_text(encoding="utf8"))
D, s103 = C["dates"], C["slope"]["10_3"]
pcs = [v for v in s103 if v is not None]
print(f"자료 {D[0]} ~ {D[-1]} · {len(D)}주"
      f" · 10년-3년 값 {len(pcs)}주")
RG = {"bear_steep": "상승·가팔라짐",
      "bull_steep": "하락·가팔라짐",
      "bear_flat": "상승·평탄화",
      "bull_flat": "하락·평탄화"}

def frame(i):            # bnd_curve.html:38
    s = s103[i]
    rank = sum(v < s for v in pcs) / len(pcs) * 100
    return s, rank

print("주          10-3년 백분위 수준 국면     52주 전")
for d in ["2021-09-24", "2022-09-23", "2022-09-30",
          "2022-10-21", D[-1]]:
    i = D.index(d); s, rank = frame(i)
    j = max(0, i - 52)
    print(f"{d} {s:+6.1f} {rank:5.0f} {C['level_pct'][i]:4.0f}"
          f" {RG.get(C['regime'][i], '—'):8s} {s103[j]:+6.1f}")
lo = min(range(len(D)), key=lambda i: s103[i])
print(f"가장 평평한 주 {D[lo]} {s103[lo]:+.1f}bp"
      f" · 0 아래 {sum(v < 0 for v in pcs)}주")
print("곡선 국면(13주 변화):  주  비중  10년물  기울기")
for k, nm in RG.items():
    x = C["regime_stats"][k]
    print(f"  {nm:12s} {x['weeks']:4d} {x['share']:4.0%}"
          f" {x['avg_d10_bp']:+6.1f} {x['avg_dslope_bp']:+6.1f}")
print("국면이 빈 첫 주:", sum(r is None for r in C["regime"]))
two = C["shape_vs3"]["2"]
f2 = next(i for i, v in enumerate(two) if v is not None)
print(f"2년물 모양 값 첫 주 {D[f2]} (앞 {f2}주 비어 있음)")
print("지금:", C["slope_now"]["10_3"],
      RG.get(C["regime_current"]))
