# ch25_baseline_eval.py - 이 책이 알 수 없는 것 세 가지를 저장 자료로 센다.
# ① 기준선 길이(news_derive.py 의 got_days) ② 규칙 판정의 오차와 그 구간 ③ 화면 숫자의 '지금' 기준
# 읽는 파일: data/items.jsonl, out/issue_freq.json, out/tag_accuracy.json, out/sentiment_accuracy.json
import datetime as dt, json, math, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없습니다. 사이트 소스가 없으면 ch25/out/ 의 출력 파일을 읽으면 된다."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
J = lambda p: json.loads((ROOT / p).read_text(encoding="utf8"))
items = [json.loads(l) for l in (ROOT / "data/items.jsonl").read_text(encoding="utf8").splitlines() if l.strip()]
ISS, TA, SA = J("out/issue_freq.json"), J("out/tag_accuracy.json"), J("out/sentiment_accuracy.json")

# ① 기준선: 수집기가 실제로 돈 날의 수(news_derive.py 94줄과 같은 식)
got_days = len({(it["got"] or "")[:10] for it in items})
ts = sorted(it["ts"] for it in items if it.get("ts"))
print(f"제목 {len(items)}건, 게시 시각 범위 {ts[0][:16]} ~ {ts[-1][:16]}")
print(f"수집일 종류 {sorted({(it['got'] or '')[:10] for it in items})} -> got_days = {got_days}")
print(f"저장된 baseline_days_collected = {ISS['baseline_days_collected']}, z 가 있는 칸 "
      f"{sum(t[g]['z'] is not None for t in ISS['topics'] for g in ('KR', '해외'))}/{2 * len(ISS['topics'])}")
print(f"z 계산까지 남은 수집일: {28 - got_days}일(하루도 빠짐없이 돈다는 가정)")

# ② 규칙 판정의 오차: 윌슨 95% 구간
def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return f"{p * 100:.1f}% [{(c - h) * 100:.1f}, {(c + h) * 100:.1f}]"
print("\n주제 태깅 오분류(제작자 판정 표본)")
for s in TA["samples"]:
    print(f"  {s['label'].split('(')[0]:<10} {s['wrong']:>3}/{s['n']}  {wilson(s['wrong'], s['n'])}")
print(f"  화면 '태깅 정확도' = 100 - {TA['final_error_rate'] * 100:.1f} = {100 - TA['final_error_rate'] * 100:.1f}%")

print("\n감성 규칙 대 참조 라벨(사용자 정답 아님)")
for key in ("claude300",):                     # silver120 은 사전이 본 표본이라 상한이다
    m = SA[key]; k = round(m["accuracy"] * m["n"])
    print(f"  {key:<9} n={m['n']} 정확도 {wilson(k, m['n'])}")
    for c in ("neg", "pos"):
        x = m[c]; tp = round(x["precision"] * x["pred"])
        print(f"    {c}: 맞힌 {tp}건 / 규칙 판정 {x['pred']} / 참조 {x['gold']}"
              f" -> 정밀 {tp / x['pred']:.3f}, 재현 {tp / x['gold']:.3f}")

# ③ '최근 48시간' 칸: 기준 시각에 따라 달라진다(build.py terminal_data 는 빌드하는 순간을 쓴다)
NEWS = [x for x in items if x.get("ts") and x["cat"] in ("news", "policy")]
def n48(now):
    return sum(0 <= (now - dt.datetime.fromisoformat(x["ts"])).total_seconds() / 3600 < 48 for x in NEWS)
asof = dt.datetime.fromisoformat(ISS["asof"])
print(f"\n최근 48시간 제목 수: 자료 수집 시각 기준 {n48(asof):,}건,"
      f" 나흘 뒤 빌드 기준 {n48(asof + dt.timedelta(days=4)):,}건")
