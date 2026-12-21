# ch19_tariff_split.py - 관세 사건을 '부과'와 '완화'로 나눠 읽는다.
# 1) A1 화면의 무역·관세 미리 채움(관세 부과·인상 + 관세 완화·합의, 원/달러, 5거래일)을 다시 계산
# 2) 사례 비교실의 관세 유형 6건(out/case_library.json)의 +5·+20·+60일 S&P500
# 읽는 자료: AIPORT_ROOT/site2/analysis_src/research/assets/market_data.js, AIPORT_ROOT/out/case_library.json
import os, sys, json
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없습니다. 사이트 소스가 없으면 ch19/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
t = (ROOT / "site2/analysis_src/research/assets/market_data.js").read_text(encoding="utf-8")
MK = json.loads(t[t.index("=") + 1:].strip().rstrip(";"))
CASE = json.loads((ROOT / "out/case_library.json").read_text(encoding="utf-8"))
DATES, S = MK["long"]["dates"], MK["long"]["s"]

def at(d):
    return next(i for i, x in enumerate(DATES) if x >= d)

def ev_ret(key, d, win):         # A1: 사건 전날 -> D+win-1
    v = S[key]; i = at(d); a, b = v[i - 1], v[i + win - 1]
    if a is None or b is None: return None
    return (b - a) * 100 if key == "tnx" else (b / a - 1) * 100

def med(a):
    b = sorted(a); n = len(b); return b[n // 2] if n % 2 else (b[n // 2 - 1] + b[n // 2]) / 2

def line(types, key, win, unit="%"):
    evs = [e for e in MK["ev"] if e[1] in types]
    v = [ev_ret(key, e[0], win) for e in evs]
    v = [x for x in v if x is not None]
    return len(v), med(v), sum(x > 0 for x in v) / len(v), min(v)

name = lambda k: MK["evt"][k]["ko"]
n, m, up, lo = line({"tariff", "tariffoff"}, "usdkrw", 5)
print(f"[미리 채움] {name('tariff')}·{name('tariffoff')} 사건 {n}건 뒤 5거래일, 원/달러 중앙 {m:+.1f}%, 오른 비율 {up:.0%}, 최악 {lo:+.1f}%")
print()
for k in ("tariff", "tariffoff"):
    print(f"{name(k)}:")
    for e in sorted([e for e in MK["ev"] if e[1] == k], key=lambda e: e[0]):
        print(f"  {e[0]}  {e[2]:<22}  원/달러 5일 {ev_ret('usdkrw', e[0], 5):+5.1f}%  S&P 500 20일 {ev_ret('spx', e[0], 20):+5.1f}%")
print()
print("종류별 20거래일 중앙값(A2 사건 반응 지도와 같은 칸)")
for k in ("tariff", "tariffoff"):
    row = [f"{lab} {line({k}, key, 20)[1]:+.1f}%" for key, lab in (("spx", "S&P 500"), ("kospi", "코스피"), ("usdkrw", "원/달러"))]
    print(f"  {name(k)} (n={line({k}, 'spx', 20)[0]}): " + " · ".join(row))
print()
T = CASE["types"]["tariff"]
print(f"사례 비교실 관세 유형: {len(T['cases'])}건, 잰 것 {T['label']}")
for c in T["cases"]:
    p = dict((a, b) for a, b in c["path"])
    print(f"  {c['date']}  {c['name']:<16}  +5일 {p[5]:+5.1f}%  +20일 {p[20]:+5.1f}%  +60일 {p[60]:+5.1f}%")
e05 = next(e for e in MK["ev"] if e[2].startswith("상호관세"))
print(f"\nA1 목록의 상호관세 사건 날짜: {e05[0]} ({e05[2]}) / 사건 박물관 E05: 2025-04-02")
