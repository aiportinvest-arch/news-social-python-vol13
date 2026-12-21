# case_library.py 의 idx0·path_series 를 ast 로 꺼내 FOMC·관세 사례의 S&P500 경로를 공개 시세 사본으로 다시 만든다
import os, sys, ast, json
from pathlib import Path
import pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없습니다. 사이트 소스가 없으면 ch08/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
AD = ROOT / "analysis_data"
tree = ast.parse((AD / "case_library.py").read_text(encoding="utf8"))
fns = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in ("idx0", "path_series")]
for f in fns:
    print(f.name, "줄", f.lineno, "~", f.end_lineno)

d = pd.read_csv(AD / "raw_static" / "fred_SP500.csv")
d.columns = ["date", "v"]
d["date"] = pd.to_datetime(d["date"])
d["v"] = pd.to_numeric(d["v"], errors="coerce")
SPX = d.dropna().set_index("date")["v"]
ns = {"pd": pd, "TD": SPX.index}
exec(compile(ast.Module(fns, []), "case_library.py", "exec"), ns)

CL = json.loads((ROOT / "out" / "case_library.json").read_text(encoding="utf8"))
for key in ("fomc", "tariff"):
    for c in CL["types"][key]["cases"]:
        if c["date"] < "2016-12-08":
            continue
        p = ns["path_series"](SPX, c["date"])
        diff = max(abs(a[1] - b[1]) for a, b in zip(p, c["path"]))
        t0 = ns["TD"][ns["idx0"](c["date"])].date()
        print(f"{key:6s} {c['date']} t0={t0} 점 {len(p)} · +20 {dict(p)[20]:+6.2f} (저장 {dict(c['path'])[20]:+6.2f}) · 최대 차이 {diff:.2f}%p")

# 관세 사례 날짜가 사건 박물관과 하루 다르다(E05 2025-04-02 vs 2025-04-03)
EL = json.loads((ROOT / "out" / "event_library.json").read_text(encoding="utf8"))
e05 = next(e for e in EL["events"] if e["id"] == "E05")
tc = next(c for c in CL["types"]["tariff"]["cases"] if c["date"].startswith("2025"))
print("\n박물관 E05", e05["date"], "+20", e05["spx"][30], "+60", e05["spx"][70])
print("비교실 관세", tc["date"], "+20", dict(tc["path"])[20], "+60", dict(tc["path"])[60])
