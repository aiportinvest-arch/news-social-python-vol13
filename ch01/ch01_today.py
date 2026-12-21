# ch01_today.py - 첫 화면의 '한 흐름' 띠(원천 수)와 '오늘 한눈에' 세 칸을 파생 JSON 으로 다시 만든다
# 읽는 자료: AIPORT_ROOT/out/ 의 source_status.json, social_rank.json, issue_freq.json,
#            policy_calendar.json, sentiment.json (읽기만 한다)
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch01/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
OUT = Path(os.environ["AIPORT_ROOT"]) / "out"


def load(name):
    return json.loads((OUT / name).read_text(encoding="utf8"))


# 1) 원천 수: build.py:195 의 SRCS(원천 현황 표) + ext24.py:191-192 의 유튜브 한 줄
st = load("source_status.json")
srcs = [{"id": r["src"], "cat": r["category"], "ok": r["http"] == 200} for r in st["sources"]]
yt = str(load("social_rank.json")["status"].get("youtube", ""))
if not any(s["id"] == "youtube" for s in srcs):
    srcs.append({"id": "youtube", "cat": "social", "ok": yt.startswith("정상")})
by = {}
for s in srcs:
    by[s["cat"]] = by.get(s["cat"], 0) + 1
print("source_status.json:", st["total"], "곳, 정상", st["ok"], "| 기준", st["asof"][:16])
print("화면의 원천(SRCS):", len(srcs), "곳, 정상", sum(s["ok"] for s in srcs), "| 구분별", by)
print("흐름 띠 ① 수집 문구: 원천 %d곳의 제목·정책·소셜 순위" % len(srcs))

# 2) 오늘 가장 많이 다뤄진 이슈: 국내+해외 합이 큰 순서로 3개(ext.py:134)
iss = load("issue_freq.json")
top = sorted(iss["topics"], key=lambda r: -(r["KR"]["count_today"] + r["해외"]["count_today"]))
print("\n[오늘 가장 많이 다뤄진 이슈] 국내 / 해외 (합)")
for r in top[:3]:
    k, o = r["KR"]["count_today"], r["해외"]["count_today"]
    print(f"  {r['topic']:<10} {k:>3} / {o:<3} ({k + o})")
print("  4위 이하:", ", ".join(f"{r['topic']} {r['KR']['count_today'] + r['해외']['count_today']}" for r in top[3:6]))

# 3) 다가오는 정책 일정: 국회 입법예고를 뺀 앞의 3개(ext.py:135)
cal = load("policy_calendar.json")
print("\n[다가오는 정책 일정]", cal["formula"])
for e in [x for x in cal["events"] if x["bank"] != "국회"][:3]:
    print(f"  {e['bank']:<5} {e['kind']:<14} {e['date']}  D-{e['days_left']:<3} I={e['imminence']}")
n_gh = sum(1 for x in cal["events"] if x["bank"] == "국회")
print(f"  (국회 입법예고 의견 마감 {n_gh}줄은 이 칸에서 뺀다)")

# 4) 뉴스 분위기: 순부정 비율과 막대 길이(ext.py:137-139, 폭 = |값|/2 %)
se = load("sentiment.json")
print("\n[뉴스 분위기]", se["label"], "|", se["definition"])
for k in ("전체", "국내", "해외"):
    v = se["today"][k]
    w = min(100, abs(v["net_neg_pct"])) / 2
    side = "오른쪽(부정)" if v["net_neg_pct"] > 0 else "왼쪽(긍정)"
    print(f"  {k:<3} n={v['n']:>5}  부정 {v['neg_pct']:>4}%  긍정 {v['pos_pct']:>4}%  순부정 {v['net_neg_pct']:+.1f}%  막대 {w:.2f}% {side}")
neg = round(se["today"]["전체"]["n"] * se["today"]["전체"]["neg_pct"] / 100)
pos = round(se["today"]["전체"]["n"] * se["today"]["전체"]["pos_pct"] / 100)
print(f"  검산: 부정 약 {neg}건, 긍정 약 {pos}건 -> ({neg} - {pos}) / {se['today']['전체']['n']} = {(neg - pos) / se['today']['전체']['n'] * 100:.1f}%")
print("  평소 대비:", se["vs_usual"], "| 기준선 일수", se["baseline_days"], "|", se["vs_usual_note"])
