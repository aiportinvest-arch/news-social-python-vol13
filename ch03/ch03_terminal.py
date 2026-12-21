# ch03_terminal.py - 뉴스 터미널 자료(build.py 의 terminal_data)를 '지금' 시각을 바꿔 가며 다시 만든다
# 읽는 자료: AIPORT_ROOT/data/items.jsonl, out/issue_freq.json, site2/build.py(이름만 뽑음),
#            collectors/news_derive.py(함수만), collectors/sentiment.py
import ast
import datetime as dt
import json
import os
import re
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch03/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])


def pick(path, keep):
    body = [n for n in ast.parse(path.read_text(encoding="utf8")).body
            if (isinstance(n, ast.FunctionDef) and n.name in keep)
            or (isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") in keep)]
    ns = {"re": re}
    exec(compile(ast.Module(body=body, type_ignores=[]), path.name, "exec"), ns)
    return ns


nd = pick(ROOT / "collectors" / "news_derive.py", {"TOPICS", "WEAK", "ENT", "_RX", "_rx", "_NOPRE", "_hit", "tag"})
bd = pick(ROOT / "site2" / "build.py", {"_STOP_KO", "_STOP_EN", "_toks"})
sys.path.insert(0, str(ROOT / "collectors"))
from sentiment import score as senti  # noqa: E402

items = [json.loads(x) for x in (ROOT / "data" / "items.jsonl").read_text(encoding="utf8").splitlines() if x.strip()]
items.sort(key=lambda x: (x.get("ts") or "", x.get("seq") or 0), reverse=True)
NEWS = [x for x in items if x.get("ts") and x["cat"] in ("news", "policy")]   # build.py:202-203
iss = json.loads((ROOT / "out" / "issue_freq.json").read_text(encoding="utf8"))
TOP = sorted(iss["topics"], key=lambda r: -(r["KR"]["count_today"] + r["해외"]["count_today"]))[:9]


def terminal(now):  # build.py:245-268 과 같은 계산(그림 좌표·툴팁만 뺐다)
    topics = [r["topic"] for r in TOP]
    ti = {t: i for i, t in enumerate(topics)}
    recent = [(x, (now - dt.datetime.fromisoformat(x["ts"])).total_seconds() / 3600) for x in NEWS]
    recent = [(x, a) for x, a in recent if 0 <= a < 48]
    heat, kw, kwt, srcc, neg = [[0] * 24 for _ in topics], {}, {}, {}, 0
    for x, age in recent:
        srcc[x["src"]] = srcc.get(x["src"], 0) + 1
        tg = [g for g in nd["tag"](x["title"], x["lang"]) if g in ti]
        neg += senti(x["title"], x["lang"]) < 0
        if tg and age < 24:
            for g in tg:
                heat[ti[g]][23 - int(age)] += 1
        for w in set(bd["_toks"](x["title"], x["lang"])):
            kw[w] = kw.get(w, 0) + 1
            for g in tg:
                kwt[(w, g)] = kwt.get((w, g), 0) + 1
    top_kw = [w for w, c in sorted(kw.items(), key=lambda kv: -kv[1]) if c >= 3][:26]
    edges = [(w, g, c) for (w, g), c in kwt.items() if w in top_kw and c >= 2]
    return topics, recent, heat, top_kw, edges, srcc, neg


for label, now in (("화면 사본을 만든 날(2026-11-23)", dt.datetime(2026, 11, 23, 1, 38, tzinfo=dt.timezone.utc)),
                   ("자료 기준 시각", dt.datetime.fromisoformat(iss["asof"])),
                   ("기준 시각 13시간 뒤(추정)", dt.datetime(2026, 11, 20, 6, 54, tzinfo=dt.timezone.utc))):
    topics, recent, heat, top_kw, edges, srcc, neg = terminal(now)
    print(f"[{label}] now = {now.isoformat()[:16]}")
    print(f"  48시간 제목 {len(recent)}건, 매체 {len(srcc)}곳, 핵심어 {len(top_kw)}개, 연결선 {len(edges)}개, 부정 점수 {neg}건")
    if not recent:
        print("  -> 점·열지도·그래프가 모두 빈다(화면 상단 '48시간 제목 0')")
        continue
    v, i, j = max((heat[i][j], i, j) for i in range(len(topics)) for j in range(24))
    print(f"  열지도 가장 밝은 칸: {topics[i]} {j}열(= {23 - j}~{24 - j}시간 전) {v}건")
    print("  매체 상위 5:", ", ".join(f"{s} {c}" for s, c in sorted(srcc.items(), key=lambda kv: -kv[1])[:5]))
    print("  핵심어 상위 8:", ", ".join(top_kw[:8]))
