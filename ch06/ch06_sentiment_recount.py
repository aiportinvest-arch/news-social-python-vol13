# 6장: 관제실 '순부정(규칙)'을 수집 제목에서 다시 센다(news_derive.py:152-178 의 순서 그대로).
# 규칙 채점기 sentiment.score 와 주제 태거 news_derive.tag 는 import 로 불러 쓴다(둘 다 계산만 하는 함수).
# 162줄(해외 검색어 inflation·tariff 지우기)을 켠 셈과 끈 셈을 나란히 놓고 저장값(화면)과 견준다.
import os, sys, re, json, datetime as dt
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch06/out/ 의 출력 파일을 읽으면 된다."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "collectors"))
from sentiment import score
from news_derive import tag

S = json.load(open(ROOT / "out" / "sentiment.json", encoding="utf8"))
now = dt.datetime.fromisoformat(S["asof"])          # 배치가 돈 시각을 '지금'으로 고정
items = [json.loads(l) for l in open(ROOT / "data" / "items.jsonl", encoding="utf8")]
seen, uniq = set(), []                               # news_derive.py:82-87 중복 제거
for it in items:
    if it["cat"] not in ("news", "policy"): continue
    k = re.sub(r"[^0-9a-z가-힣]", "", it["title"].lower())[:40]
    if not k or (k, it["region"]) in seen: continue
    seen.add((k, it["region"])); uniq.append(it)

def recent(it):
    try: return (now - dt.datetime.fromisoformat(it.get("ts") or it["got"])).total_seconds() < 86400
    except Exception: return False
win = [it for it in uniq if recent(it)]

def run(strip):
    g = {"전체": [], "국내": [], "해외": []}; bt = {}
    for it in win:
        tt = re.sub(r"(?i)\b(inflation|tariffs?)\b", " ", it["title"]) if strip and it["src"] == "gnews_us_fed" else it["title"]
        s = score(tt, it["lang"]); g["전체"].append(s); g["국내" if it["region"] == "KR" else "해외"].append(s)
        for tp in tag(it["title"], it["lang"]): bt.setdefault(tp, []).append(s)
    return {**g, **bt}

def m(v):
    n = len(v)
    if n < 30: return None
    ng, ps = sum(1 for x in v if x < 0), sum(1 for x in v if x > 0)
    return round((ng - ps) / n * 100, 1), round(ng / n * 100, 1), round(ps / n * 100, 1)

on, off = run(True), run(False)
print(f"기준 시각 {S['asof'][:16]} UTC · 수집 {len(items)}건 → 중복 제거 {len(uniq)}건 → 최근 24시간 {len(win)}건")
print(f"{'묶음':<9}{'n':>6}{'검색어 지움':>11}{'안 지움(부정%/긍정%)':>22}{'저장값':>8}")
keys = ["전체", "국내", "해외"] + sorted(S["by_topic"], key=lambda k: -S["by_topic"][k]["n"])
for k in keys:
    sv = (S["today"].get(k) or S["by_topic"].get(k)); a, b = m(on.get(k, [])), m(off.get(k, []))
    if a is None: print(f"{k:<9}{len(on.get(k, [])):>6}   표본 부족(30건 미만)"); continue
    print(f"{k:<9}{sv['n']:>6}{a[0]:>+10.1f}%{b[0]:>+11.1f}% ({b[1]}/{b[2]}){sv['net_neg_pct']:>+8.1f}%")
moved = sum(1 for a, b in zip(on["해외"], off["해외"]) if a != b)
print(f"해외 184건 중 검색어를 지우면 점수가 바뀌는 제목: {moved}건")

# 정확도 표의 비율을 건수로 되돌리기(out/sentiment.json 의 accuracy)
A = S["accuracy"]["claude300"]
print(f"\n참조 라벨 300건: 정확도 {A['accuracy']} → 맞은 건수 약 {round(A['accuracy'] * A['n'])}")
for k, lab in (("neg", "부정"), ("pos", "긍정")):
    d = A[k]; hit = round(d["recall"] * d["gold"])
    print(f"  {lab}: 규칙 표시 {d['pred']}건 중 맞음 {round(d['precision'] * d['pred'])} (정밀도 {d['precision']}) · 라벨 {d['gold']}건 중 찾음 {hit}, 놓침 {d['gold'] - hit} (재현율 {d['recall']})")
print(f"  같은 300건의 순부정: 규칙 {(A['neg']['pred'] - A['pos']['pred']) / 3:+.1f}% · 라벨 {(A['neg']['gold'] - A['pos']['gold']) / 3:+.1f}%")
for t in ("Fed hikes rates again", "Inflation cools as prices ease"):
    print(f"  예문 '{t}' → {score(t, 'ko' if re.search('[가-힣]', t) else 'en'):+d}")
