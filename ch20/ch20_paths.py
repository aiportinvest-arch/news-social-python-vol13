# ch20_paths.py - 금융 불안·환율 사건(E06·E07·E15)의 경로를 사건 박물관 자료에서 다시 읽고,
# E06 카드의 '같은 유형 9건 중앙값 +20일'이 어떤 아홉 값에서 나오는지 펼친다.
# 읽는 자료: AIPORT_ROOT/out/event_library.json
import os, sys, json
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없습니다. 사이트 소스가 없으면 ch20/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
LIB = json.loads((ROOT / "out/event_library.json").read_text(encoding="utf-8"))
EV = {e["id"]: e for e in LIB["events"]}
D = 10

def ext(p, f):
    t = p[D:]; k = f(range(len(t)), key=lambda i: t[i]); return t[k], k

def median(v):
    v = sorted(v); n = len(v); return v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2

print("사건  S&P500: 첫날 · 바닥(D+k) · +20 · +60      원/달러: 첫날 · 최고(D+k) · +5 · +20 · +60")
for i in ("E06", "E07", "E15"):
    s, k = EV[i]["spx"], EV[i]["krw"]
    lo, a = ext(s, min); hi, b = ext(k, max)
    print(f"{i}  {s[D]:+5.1f} · {lo:+5.1f}(D+{a:<2}) · {s[D+20]:+5.1f} · {s[D+60]:+5.1f}"
          f"        {k[D]:+5.1f} · {hi:+5.1f}(D+{b:<2}) · {k[D+5]:+5.1f} · {k[D+20]:+5.1f} · {k[D+60]:+5.1f}")
print()
for i in ("E06", "E07", "E15"):
    e = EV[i]
    print(f"{i} 직전 VIX {e['vix'][D-1]:.1f} → 사건일 {e['vix'][D]:.1f}, 미 10년물 +5일 {e['ust'][D+5]:+.0f}bp, "
          f"KOSPI 첫날 {e['kospi'][D]:+.1f}%, 국면 {e['reg']['rate']}·{e['reg']['vol']}")
print()
for i in ("E06", "E07", "E15"):
    e = EV[i]
    same = [z for z in LIB["events"] if z["type"] == e["type"] and z["id"] != e["id"] and z["spx"] and z["review"] == "ok"]
    vals = [z["spx"][D + 20] for z in same]
    pointwise = median(vals)                     # site.js 는 날마다 중앙값을 낸 뒤 30번을 읽는다(한 시점이면 같은 값)
    print(f"{i} 유형={e['type']} 같은 유형 {len(same)}건 → 중앙 +20일 {pointwise:+.1f}%, 이번 사건 {e['spx'][D+20]:+.1f}%")
    for z in sorted(same, key=lambda z: z["spx"][D + 20]):
        print(f"     {z['id']} {z['date']} {z['spx'][D+20]:+6.1f}%  {z['ko']}")
neg = [z for z in LIB["events"] if z["type"] == "fin" and z["id"] != "E06" and z["spx"][D + 20] < 0]
print(f"\nE06 같은 유형 가운데 +20일이 마이너스: {len(neg)}건")
