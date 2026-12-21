# case_worker/topic_worker.py 에서 guard·fallback_map·sim 과
# 상수만 ast 로 꺼내 돌린다(모듈 import·네트워크 없음).
import os, sys, ast, re, difflib
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch11/out/ 의"
          " 출력 파일을 읽으면 된다.")
    sys.exit(2)
p = Path(os.environ["AIPORT_ROOT"]) / "case_worker/topic_worker.py"
WANT = {"TOPICS", "ET", "AS", "RI", "REGS", "ASSET", "BASE_ET",
        "BASE_WIKI", "KW", "SIM_MIN", "POL_KO", "POL_UP",
        "POL_DOWN", "guard", "fallback_map", "normsim",
        "guard_sig", "sim"}
keep = []
for n in ast.parse(p.read_text(encoding="utf8")).body:
    names = {getattr(t, "id", None)
             for t in getattr(n, "targets", [])}
    if (names | {getattr(n, "name", None)}) & WANT:
        keep.append(n)
ns = {"re": re, "difflib": difflib}
exec(compile(ast.Module(body=keep, type_ignores=[]),
             "topic_worker", "exec"), ns)

print("① guard: 목록 밖 값을 섞은 가상 응답")
raw = {"base_topic": "금리", "event_types":
       ["rates", "housing", "re", "fomc", "fin"],
       "asset": "house", "confidence": "1.7",
       "regime_indicators": ["dgs10", "mortgage", "dgs10"],
       "wiki_titles": ["Mortgage", " ", 3], "off_scope": "no"}
g = ns["guard"](raw, "주택담보대출 금리")
for k in ("base_topic", "event_types", "asset",
          "regime_indicators", "confidence", "off_scope"):
    print(f"  {k}: {g[k]}")

print("② fallback_map: 가장 긴 키워드")
for q in ["주택담보대출 금리 오르면?", "비트코인 ETF 승인 뒤",
          "oil and stock prices", "오늘 점심 뭐 먹지"]:
    o = ns["fallback_map"](q)
    hit = [w for w in ns["KW"] if w in q.lower()]
    print(f"  {q} {hit} → {o['base_topic']}, {o['asset']}")

print(f"③ sim: 재사용 문턱 {ns['SIM_MIN']}")
pairs = [("연준 금리 인상 뒤 집값은?", "연준 금리 인하 뒤 집값은?"),
         ("관세 15% 부과 뒤 환율", "관세 20% 부과 뒤 환율"),
         ("연준 금리 인상 뒤 집값은?", "연준 금리 인상 뒤에 집값은?"),
         ("Fed rate hikes and housing",
          "Fed rate cuts and housing")]
for a, b in pairs:
    na, nb = ns["normsim"](a), ns["normsim"](b)
    r = difflib.SequenceMatcher(None, na, nb,
                                autojunk=False).ratio()
    s = ns["sim"](a, b)
    print(f"  {a} / {b}\n    비율 {r:.3f} sim {s:.3f} →",
          "재사용" if s >= ns["SIM_MIN"] else "새로 계산")
