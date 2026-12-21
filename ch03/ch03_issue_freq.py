# ch03_issue_freq.py - 수집 원자료(items.jsonl)에서 주제 x 지역 8칸 건수를 다시 세어 저장된 issue_freq.json 과 맞추고,
# 기준선이 28일 쌓였다고 가정하고 z 를 계산해 본다
# 읽는 자료: AIPORT_ROOT/data/items.jsonl, out/issue_freq.json, collectors/news_derive.py(함수만), safety.py
import ast
import datetime as dt
import json
import os
import re
import statistics as st
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch03/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
KEEP = {"TOPICS", "WEAK", "ENT", "_RX", "_rx", "_NOPRE", "_hit", "tag", "NEWS_CATS"}
body = [n for n in ast.parse((ROOT / "collectors" / "news_derive.py").read_text(encoding="utf8")).body
        if (isinstance(n, ast.FunctionDef) and n.name in KEEP)
        or (isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") in KEEP)]
nd = {"re": re}
exec(compile(ast.Module(body=body, type_ignores=[]), "news_derive.py", "exec"), nd)
sys.path.insert(0, str(ROOT / "collectors"))
import safety  # noqa: E402  (log_path 를 주지 않으면 아무것도 쓰지 않는다)

items = [json.loads(x) for x in (ROOT / "data" / "items.jsonl").read_text(encoding="utf8").splitlines() if x.strip()]
items, n1 = safety.filter_titles(items, "title")
items, n2 = safety.filter_titles(items, "summary")
saved = json.loads((ROOT / "out" / "issue_freq.json").read_text(encoding="utf8"))
now = dt.datetime.fromisoformat(saved["asof"])          # 저장 시각을 '지금'으로 둔다
print("items.jsonl", len(items), "줄(주입 마커 제외", n1 + n2, "줄) | 기준 시각", saved["asof"][:16])

# news_derive.py:82-87 과 같은 중복 제거: 소문자·숫자·한글만 남긴 앞 40자 + 지역
seen, uniq = set(), []
for it in items:
    if it["cat"] not in nd["NEWS_CATS"]:
        continue
    k = re.sub(r"[^0-9a-z가-힣]", "", it["title"].lower())[:40]
    if not k or (k, it["region"]) in seen:
        continue
    seen.add((k, it["region"]))
    uniq.append(it)
got_days = len({(it["got"] or "")[:10] for it in items})
print("중복 제거 뒤", len(uniq), "건 (저장값", saved["n_articles_unique"], ") | 수집한 날", got_days, "일 (저장값", saved["baseline_days_collected"], ")")


def bucket(it):  # news_derive.py:89-93, 0 = 최근 24시간, 7 = 7~8일 전
    b = int((now - dt.datetime.fromisoformat(it.get("ts") or it["got"])).total_seconds() // 86400)
    return b if 0 <= b < 8 else None


cnt = {}
for it in uniq:
    grp = "KR" if it["region"] == "KR" else "해외"
    b = bucket(it)
    if b is None:
        continue
    for tp in nd["tag"](it["title"], it["lang"]):
        cnt[(tp, grp, b)] = cnt.get((tp, grp, b), 0) + 1

same = 0
print(f"\n{'주제':<9}{'지역':<4} 다시 센 8칸(D-7..D-0)          저장값과  z(28일 가정)  * 오늘 20건 이상만")
for r in saved["topics"]:
    for grp in ("KR", "해외"):
        s = [cnt.get((r["topic"], grp, b), 0) for b in range(7, -1, -1)]
        ok = s == r[grp]["series_24h_buckets"]
        same += ok
        hist, last = s[:-1], s[-1]
        z = round((last - st.mean(hist)) / st.pstdev(hist), 2) if st.pstdev(hist) > 0 else None
        if last >= 20:  # 오늘 20건 이상인 칸만 찍는다
            print(f"{r['topic']:<9}{grp:<4} {str(s):<30} {'같음' if ok else '다름'}   {z}")
print("24칸 가운데 저장값과 같은 칸:", same)
k = saved["topics"][0]["KR"]
print("저장된 z:", k["z"], "|", k["z_basis"])
tot = sum(r["KR"]["count_today"] for r in saved["topics"])
print("국내 오늘 합", tot, "-> 금리·통화정책 비중", round(71 / tot, 3), "(저장값", saved["topics"][0]["KR"]["share_today"], ")")
