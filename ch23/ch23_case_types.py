# ch23_case_types.py — 사례 비교실의 기업 유형 두 개(실적 쇼크·경영진 복귀)를 out/case_library.json 에서 다시 센다.
# 회사 이름은 찍지 않는다: 사건일 순서로 '사례 1, 2, …' 라고 부르고, E12 는 날짜(2022-10-27)로만 찾는다.
# 경로 값은 case_library.py path_stock() 의 정의대로 '누적 수익률끼리 뺀' 초과수익이다.
import os, sys, json, statistics as st
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch23/out/ch23_case_types.txt 를 읽으면 된다.")
    sys.exit(2)
CL = json.loads((Path(os.environ["AIPORT_ROOT"]) / "out" / "case_library.json").read_text(encoding="utf-8"))
print("자료 기준 시각:", CL["asof"][:10], "· 지금 국면:", " · ".join(CL["now"]["regime"].values()))
print("유형별 사례 수:", {k: len(v["cases"]) for k, v in CL["types"].items()})


def val(case, t):
    """path 는 [[t, 값], ...] (t = −10..+60, 사건 전날 t=−1 이 0)."""
    return dict((int(a), b) for a, b in case["path"])[t]


def table(key, mark_date=None):
    T = CL["types"][key]
    cs = sorted(T["cases"], key=lambda c: c["date"])
    print(f"\n[{key}] 단위: {T['label']} · {len(cs)}건")
    for n, c in enumerate(cs, 1):
        tag = " ← E12" if c["date"] == mark_date else ""
        r = c["regime"]
        print(f"  사례 {n} {c['date']} ({r['rate']}·{r['vol']})  t-1 {val(c, -1):+.2f}  "
              f"t0 {val(c, 0):+7.2f}  +5 {val(c, 5):+7.2f}  +20 {val(c, 20):+7.2f}  +60 {val(c, 60):+7.2f}{tag}")
    print(f"  {'거래일':>6} {'중앙값':>8} {'평균':>8} {'시장 위':>6} {'최저':>8} {'최고':>8}")
    for t in (0, 5, 20, 60):
        v = [val(c, t) for c in cs]
        print(f"  {t:>+6d} {st.median(v):+8.2f} {st.mean(v):+8.2f} {sum(x > 0 for x in v):>4}건 {min(v):+8.2f} {max(v):+8.2f}")
    return cs


earn = table("earnings", mark_date="2022-10-27")
e12 = next(c for c in earn if c["date"] == "2022-10-27")
v60 = sorted((val(c, 60), c["date"]) for c in earn)
print(f"  E12 +60 순위: 6건 중 {[d for _, d in v60].index('2022-10-27') + 1}번째로 낮음(1=가장 낮음)")
print(f"  2022년 사건 수: {sum(c['date'].startswith('2022') for c in earn)}/6")
ret = table("exec_return")
v = [val(c, 60) for c in ret]
print(f"  +60 범위 폭: {max(v) - min(v):.2f}%p, 가장 이른 사례({ret[0]['date']}) +60 = {val(ret[0], 60):+.2f}%")
