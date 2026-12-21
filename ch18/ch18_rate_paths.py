# ch18_rate_paths.py - 사건 박물관 자료(out/event_library.json)에서 금리 사건 세 건의
# 첫날·바닥·+20일·+60일과 카드의 '같은 유형 중앙값 +20일'을 다시 구한다.
# 읽는 자료: AIPORT_ROOT/out/event_library.json (사이트 소스 루트)
import os, sys, json
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없습니다. 사이트 소스가 없으면 ch18/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
LIB = json.loads((ROOT / "out" / "event_library.json").read_text(encoding="utf-8"))
EV = {e["id"]: e for e in LIB["events"]}

D = 10          # 경로 71점 가운데 사건일(D)의 자리. 0번 = D-10, 70번 = D+60
def at(p, k):   # D+k 의 값
    return p[D + k]

def low(p):     # D..D+60 의 최솟값과 그 날(D+몇)
    tail = p[D:]; k = min(range(len(tail)), key=lambda i: tail[i]); return tail[k], k

def high(p):
    tail = p[D:]; k = max(range(len(tail)), key=lambda i: tail[i]); return tail[k], k

def median(v):
    v = sorted(v); n = len(v)
    return v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2

def same_type_med20(e):
    # site.js 의 select(): 같은 유형·검수됨·경로 있음·자기 자신 제외, 날마다 중앙값을 낸 뒤 30번(D+20)을 읽는다
    same = [z for z in LIB["events"] if z["type"] == e["type"] and z["id"] != e["id"] and z["spx"] and z["review"] == "ok"]
    return len(same), median([z["spx"][30] for z in same])

print(f"사건 {LIB['n']}건, 검수됨 {LIB['reviewed']}건, 경로 기준 시각 {LIB['asof'][:10]}")
print()
print("S&P500(%)   첫날   바닥(D+k)      +20일   +60일")
for i in ("E01", "E02", "E08"):
    p = EV[i]["spx"]; lo, k = low(p)
    print(f"{i} {EV[i]['date']}  {at(p,0):+5.1f}  {lo:+5.1f}(D+{k:<2})  {at(p,20):+6.1f}  {at(p,60):+6.1f}")
print()
print("미 10년물(bp) 첫날  +5일  최고(D+k)     +20일  +60일")
for i in ("E01", "E02", "E08"):
    p = EV[i]["ust"]; hi, k = high(p)
    print(f"{i}            {at(p,0):+4.0f}  {at(p,5):+4.0f}  {hi:+4.0f}(D+{k:<2})  {at(p,20):+5.0f}  {at(p,60):+5.0f}")
print()
s60 = [at(EV[i]["spx"], 60) for i in ("E01", "E02", "E08")]
print(f"60일 S&P500 범위: {max(s60) - min(s60):.1f}%p")
print()
print("카드 칸: 직전 VIX · 원/달러 +5일 · 같은 유형 수 · 같은 유형 중앙값 +20일 · 국면")
for i in ("E01", "E02", "E08"):
    e = EV[i]; n, m = same_type_med20(e); r = e["reg"]
    print(f"{i}  VIX {e['vix'][9]:.1f} · 원/달러 {at(e['krw'],5):+.1f}% · {n}건 · {m:+.1f}% · {r['rate']}/{r['vol']}/{r['cycle']}")
print()
print("근거 줄(evidence):")
for i in ("E01", "E02", "E08"):
    print(f"{i}  {EV[i]['evid']}")
rates = sorted(z["id"] for z in LIB["events"] if z["type"] == "rates")
print()
print("금리 유형 10건:", ", ".join(rates))
