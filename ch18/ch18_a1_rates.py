# ch18_a1_rates.py - '과거 사건 되짚기'(A1) 화면의 한 줄 정리를 파이썬으로 다시 계산한다.
# 금리·통화정책 이슈의 미리 채움(연준 첫 인하 + 연준 인상 시작, 미 10년물, 20거래일)과
# 같은 9건을 사건 박물관 방식(사건 전날 -> D+20)으로 잰 값을 나란히 놓는다.
# 읽는 자료: AIPORT_ROOT/site2/analysis_src/research/assets/market_data.js (window.MK = {...})
import os, sys, json
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없습니다. 사이트 소스가 없으면 ch18/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
txt = (ROOT / "site2/analysis_src/research/assets/market_data.js").read_text(encoding="utf-8")
MK = json.loads(txt[txt.index("=") + 1:].strip().rstrip(";"))
DATES, S = MK["long"]["dates"], MK["long"]["s"]

def at(d):                      # watch.js W.at: d 이상인 첫 거래일의 자리
    lo, hi = 0, len(DATES) - 1
    if d > DATES[hi] or d < DATES[0]: return -1
    while lo < hi:
        m = (lo + hi) // 2
        if DATES[m] < d: lo = m + 1
        else: hi = m
    return lo

def ev_ret(v, d, win, kind):    # watch.js W.evRet: 사건 전날 종가 -> 사건일부터 win번째 거래일(D+win-1)
    i = at(d)
    if i < 1 or i + win - 1 >= len(v): return None
    a, b = v[i - 1], v[i + win - 1]
    if a is None or b is None: return None
    return (b / a - 1) * 100 if kind == "idx" else (b - a) * 100

def museum(v, d, k, kind):      # 사건 박물관 path(): 사건 전날 -> D+k
    i = at(d); a, b = v[i - 1], v[i + k]
    return (b / a - 1) * 100 if kind == "idx" else (b - a) * 100

def med(a):
    b = sorted(x for x in a if x is not None); n = len(b)
    return None if not n else (b[n // 2] if n % 2 else (b[n // 2 - 1] + b[n // 2]) / 2)

def summary(types, key, kind, win, conv):
    evs = sorted([e for e in MK["ev"] if e[1] in types], key=lambda e: e[0], reverse=True)
    rows = [(e[0], e[1], conv(S[key], e[0], win, kind)) for e in evs]
    v = [r[2] for r in rows if r[2] is not None]
    return rows, len(v), med(v), sum(x > 0 for x in v) / len(v), min(v)

name = {t: MK["evt"][t]["ko"] for t in MK["evt"]}
rows, n, m, up, lo = summary({"fedcut", "fedhike"}, "tnx", "yld", 20, ev_ret)
print(f"[A1 방식] {name['fedcut']}·{name['fedhike']} 사건 {n}건 뒤 20거래일, 미 10년물 중앙 {m:+.0f}bp, "
      f"오른 비율 {up:.0%}, 가장 나빴던 때 {lo:+.0f}bp")
mrows, *_ = summary({"fedcut", "fedhike"}, "tnx", "yld", 20, museum)
print()
print("날짜        종류            A1(D+19)  박물관(D+20)")
for (d, t, a), (_, _, b) in zip(rows, mrows):
    print(f"{d}  {name[t]:<10}  {a:+6.0f}bp   {b:+6.0f}bp")
for t in ("fedhike", "fedcut"):
    _, n1, m1, u1, l1 = summary({t}, "tnx", "yld", 20, ev_ret)
    _, n2, m2, u2, l2 = summary({t}, "spx", "idx", 20, ev_ret)
    print(f"\n{name[t]}만: n={n1}  10년물 중앙 {m1:+.0f}bp({u1:.0%} 상승)  S&P 500 중앙 {m2:+.1f}%({u2:.0%} 상승, 최악 {l2:+.1f}%)")
for w in (5, 60):
    _, n3, m3, u3, l3 = summary({"fedcut", "fedhike"}, "tnx", "yld", w, ev_ret)
    print(f"9건 {w}거래일: 10년물 중앙 {m3:+.0f}bp, 오른 비율 {u3:.0%}, 최악 {l3:+.0f}bp")
print(f"\n자료 기간 {DATES[0]} ~ {DATES[-1]} ({len(DATES)}거래일), 기준일 {MK['asof']}")

# A3 미리 채움(미 10년물 5거래일 +25bp 이상, 겹침 방지 20)도 같은 자료로 다시 센다
v = S["tnx"]
def chg5(e):
    b = e - 5
    while b > 0 and v[b] is None: b -= 1
    return None if v[b] is None or v[e] is None else (v[e] - v[b]) * 100
hits, last = [], -10**9
for i in range(5, len(v)):
    c, p = chg5(i), chg5(i - 1)
    if c is not None and c >= 25 and not (p is not None and p >= 25) and i - last >= 20: hits.append(i); last = i
after = [(v[i + 20] - v[i]) * 100 for i in hits if i + 20 < len(v)]
print(f"[A3] 10년물 5거래일 +25bp 이상: {len(hits)}번(마지막 {DATES[hits[-1]]}), 20거래일 뒤 n={len(after)} 중앙 {med(after):+.0f}bp, 오른 비율 {sum(x > 0 for x in after) / len(after):.0%}")
print("     2022년 9~10월에 걸린 날:", [DATES[i] for i in hits if DATES[i][:7] in ("2022-09", "2022-10")])
