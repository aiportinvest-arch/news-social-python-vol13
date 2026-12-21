# ch20_trigger_fx.py - 같은 유형이 적은 환율·공포 사건을 '같은 크기의 움직임'으로 모은다(A3 방식).
# 1) 원/달러 5거래일 +2% 이상(겹침 방지 10)  2) VIX 30 이상 '수준' 조건(겹침 방지 10)
# 3) 사례 비교실 엔 개입 6건(out/case_library.json)이 서로 며칠 떨어져 있고 경로가 얼마나 겹치는지
import os, sys, json
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없습니다. 사이트 소스가 없으면 ch20/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
t = (ROOT / "site2/analysis_src/research/assets/market_data.js").read_text(encoding="utf-8")
MK = json.loads(t[t.index("=") + 1:].strip().rstrip(";"))
CASE = json.loads((ROOT / "out/case_library.json").read_text(encoding="utf-8"))
DATES, S = MK["long"]["dates"], MK["long"]["s"]

def chg(v, n, e):
    b = e - n
    if b < 0: return None
    while b > 0 and v[b] is None: b -= 1
    return None if v[b] is None or v[e] is None else (v[e] / v[b] - 1) * 100

def scan(v, cond, gap):          # 처음 충족된 날만, 앞 걸린 날과 gap 거래일 이상 떨어져야
    hits, last = [], -10**9
    for i in range(5, len(v)):
        c, p = cond(v, i), cond(v, i - 1)
        if c and not p and i - last >= gap: hits.append(i); last = i
    return hits

def after(key, i, w):
    v = S[key]
    if i + w >= len(v) or v[i] is None or v[i + w] is None: return None
    return (v[i + w] - v[i]) * (100 if key == "tnx" else 1) if key in ("tnx", "vix") else (v[i + w] / v[i] - 1) * 100

def med(a):
    b = sorted(a); n = len(b); return b[n // 2] if n % 2 else (b[n // 2 - 1] + b[n // 2]) / 2

def report(title, hits, keys):
    print(f"{title}: {len(hits)}번, 마지막 {DATES[hits[-1]]}")
    for key, u in keys:
        for w in (5, 20, 60):
            v = [x for x in (after(key, i, w) for i in hits) if x is not None]
            print(f"   {key:<6} {w:>2}거래일 뒤 n={len(v):<3} 중앙 {med(v):+6.1f}{u}  오른 비율 {sum(x > 0 for x in v)/len(v):4.0%}  최악 {min(v):+6.1f}{u}")

krw = scan(S["usdkrw"], lambda v, i: (c := chg(v, 5, i)) is not None and c >= 2, 10)
report("원/달러 5거래일 +2% 이상", krw, [("usdkrw", "%"), ("spx", "%")])
print("   2022년 9월에 걸린 날:", [DATES[i] for i in krw if DATES[i].startswith("2022-09")])
vix = scan(S["vix"], lambda v, i: v[i] is not None and v[i] >= 30, 10)
report("VIX 30 이상(수준)", vix, [("vix", "pt"), ("tnx", "bp"), ("spx", "%")])
print("   2024년 8월에 걸린 날:", [DATES[i] for i in vix if DATES[i].startswith("2024-08")])
print()
T = CASE["types"]["fx"]
print(f"사례 비교실 엔 개입: {len(T['cases'])}건, 잰 것 {T['label']}")
pos = {d: i for i, d in enumerate(DATES)}
prev = None
for c in T["cases"]:
    p = dict((a, b) for a, b in c["path"])
    gap = "" if prev is None or c["date"] not in pos or prev not in pos else f"  앞 사례와 {pos[c['date']] - pos[prev]}거래일"
    print(f"  {c['date']}  +5일 {p[5]:+5.1f}%  +20일 {p[20]:+5.1f}%{gap}")
    prev = c["date"]
a = dict((k, v) for k, v in T["cases"][1]["path"]); b = dict((k, v) for k, v in T["cases"][2]["path"])
# 2차(10-21)와 3차(10-24) 경로: 3차의 t=k 는 2차의 t=k+1 과 같은 날이다(사이에 거래일 하나)
diff = [abs((1 + a[k + 1] / 100) / (1 + a[0] / 100) - (1 + b[k] / 100)) * 100 for k in range(0, 59)]
print(f"2차·3차를 같은 날짜로 맞춰 놓으면 경로 차이의 최대값 {max(diff):.2f}%p")
