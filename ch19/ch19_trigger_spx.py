# ch19_trigger_spx.py - '조건 사건 스캐너'(A3)의 계산을 파이썬으로 옮겨
# 'S&P 500 · 5거래일 변화 · 이하 · -8% · 겹침 방지 20' 조건을 다시 돌린다.
# 원유 대용 자료(reel_data.js 의 px.oil)가 몇 년을 덮는지도 함께 본다.
# 읽는 자료: AIPORT_ROOT/site2/analysis_src/research/assets/market_data.js, reel_data.js
import os, sys, json
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없습니다. 사이트 소스가 없으면 ch19/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
A = Path(os.environ["AIPORT_ROOT"]) / "site2/analysis_src/research/assets"
def js(name):
    t = (A / name).read_text(encoding="utf-8"); return json.loads(t[t.index("=") + 1:].strip().rstrip(";"))
MK, RL = js("market_data.js"), js("reel_data.js")
DATES, S = MK["long"]["dates"], MK["long"]["s"]

def chg(v, n, e):               # watch.js W.chg: e번째 날의 n거래일 변화(%)
    b = e - n
    if b < 0: return None
    while b > 0 and v[b] is None: b -= 1
    a, z = v[b], v[e]
    return None if a is None or z is None else (z / a - 1) * 100

def scan(v, k, x, gap, up=False):   # triggerscan.html run(): 처음 충족된 날 + 겹침 방지 간격
    hits, last = [], -10**9
    for i in range(max(1, k), len(v)):
        c = chg(v, k, i)
        if c is None: continue
        ok = c >= x if up else c <= x
        p = chg(v, k, i - 1); was = p is not None and (p >= x if up else p <= x)
        if ok and not was and i - last >= gap:
            hits.append(i); last = i
    return hits

def after(v, i, w):              # A3 의 after(): 걸린 날 종가 -> w거래일 뒤
    if i + w >= len(v) or v[i] is None or v[i + w] is None: return None
    return (v[i + w] / v[i] - 1) * 100

def med(a):
    b = sorted(a); n = len(b); return b[n // 2] if n % 2 else (b[n // 2 - 1] + b[n // 2]) / 2

spx = S["spx"]
hits = scan(spx, 5, -8, 20)
print(f"S&P 500 5거래일 -8% 이하, 겹침 방지 20: {len(hits)}번 ({DATES[0]} ~ {DATES[-1]})")
for i in hits:
    a20, a60 = after(spx, i, 20), after(spx, i, 60)
    print(f"  {DATES[i]}  5일 {chg(spx,5,i):+6.1f}%  20일 뒤 {'—' if a20 is None else f'{a20:+6.1f}%'}  60일 뒤 {'—' if a60 is None else f'{a60:+6.1f}%'}")
for w in (5, 20, 60):
    v = [x for x in (after(spx, i, w) for i in hits) if x is not None]
    lo = min(v); j = [after(spx, i, w) for i in hits].index(lo)
    print(f"{w:>2}거래일 뒤: n={len(v)} 중앙 {med(v):+.1f}%  오른 비율 {sum(x > 0 for x in v) / len(v):.0%}  최악 {lo:+.1f}%({DATES[hits[j]]})")
print(f"2020-03 무렵 걸린 날: {[DATES[i] for i in hits if DATES[i].startswith('2020-0')]}")
for g in (0, 5, 60):
    print(f"겹침 방지 {g:>2}로 바꾸면 {len(scan(spx, 5, -8, g))}번")
oil = RL["px"].get("oil")
n_ok = sum(x is not None for x in oil)
print(f"\n원유 대용(px.oil): {RL['dates'][0]} ~ {RL['dates'][-1]}, 값 {n_ok}개")
oh = scan(oil, 5, -8, 20)
print(f"원유 5거래일 -8% 이하, 겹침 방지 20: {len(oh)}번 {[RL['dates'][i] for i in oh]}")
