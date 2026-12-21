# event_library.py 의 path() 를 ast 로 그대로 꺼내, 공개 시세 사본(FRED)으로 저장된 경로를 다시 만든다
import os, sys, ast, json
from pathlib import Path
import pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없습니다. 사이트 소스가 없으면 ch07/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
AD = ROOT / "analysis_data"

# 1) 소스에서 path 함수만 꺼낸다(모듈을 import 하면 수집·저장 코드가 돈다)
src = (AD / "event_library.py").read_text(encoding="utf8")
fn = next(n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == "path")
print("path() 줄", fn.lineno, "~", fn.end_lineno)


def fred(name):
    d = pd.read_csv(AD / "raw_static" / f"fred_{name}.csv")
    d.columns = ["date", "v"]
    d["date"] = pd.to_datetime(d["date"])
    d["v"] = pd.to_numeric(d["v"], errors="coerce")
    return d.dropna().set_index("date")["v"]


SPX, UST, KRW, VIX = fred("SP500"), fred("DGS10"), fred("DEXKOUS"), fred("VIXCLS")
ns = {"pd": pd, "TD": SPX.index}          # 거래일 달력 = S&P500 이 있는 날
exec(compile(ast.Module([fn], []), "event_library.py", "exec"), ns)
path = ns["path"]
print("S&P500 사본", SPX.index[0].date(), "~", SPX.index[-1].date(), len(SPX), "거래일")

# 2) 주말 사건은 다음 거래일이 t0 가 된다(searchsorted)
for d in ("2020-03-15", "2023-03-12"):
    i = int(ns["TD"].searchsorted(pd.Timestamp(d)))
    if 0 < i < len(ns["TD"]):
        print(d, pd.Timestamp(d).day_name(), "→ t0 =", ns["TD"][i].date())

# 3) 저장된 경로와 비교(사본이 덮는 2016-11-21 이후 + 앞 11거래일 여유)
D = json.loads((ROOT / "out" / "event_library.json").read_text(encoding="utf8"))
rows, worst = 0, 0.0
for e in D["events"]:
    if e["date"] < "2016-12-08":
        continue
    diffs = []
    for key, s, kind in (("spx", SPX, "pct"), ("ust", UST, "bp"), ("krw", KRW, "pct"), ("vix", VIX, "lvl")):
        p, q = path(s, e["date"], kind), e[key]
        if p is None or q is None:
            diffs.append(None)
            continue
        diffs.append(max(abs(a - b) for a, b in zip(p, q)))
    rows += 1
    worst = max([worst] + [x for x in diffs if x is not None])
    if max(x or 0 for x in diffs) >= 0.02:     # 차이가 보이는 사건만 찍는다
        print(f"{e['id']} {e['date']} 최대 차이  spx {diffs[0]:.2f}%p · ust {diffs[1]:.1f}bp · krw {diffs[2]:.2f}%p · vix {diffs[3]:.1f}")
print("비교한 사건", rows, "· 지표 4개 × 71점 · 가장 큰 차이", round(worst, 2))

# 4) 끝에서 60거래일 안의 날짜는 경로가 없다
last = ns["TD"][-1]
for back in (59, 60):
    d = ns["TD"][-1 - back]
    print("마지막 거래일", last.date(), "· 뒤에 남은 거래일", back, "· 날짜", d.date(), "→", "None" if path(SPX, d, "pct") is None else "경로 있음")
