# ch19_first_bottom.py - 원자재·전쟁·관세 사건(E03·E04·E05)의 첫날·바닥·+20일·+60일을
# 사건 박물관 경로(out/event_library.json)에서 다시 읽고, 같은 유형 사건이 몇 건인지 센다.
# 읽는 자료: AIPORT_ROOT/out/event_library.json
import os, sys, json
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없습니다. 사이트 소스가 없으면 ch19/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
LIB = json.loads((ROOT / "out/event_library.json").read_text(encoding="utf-8"))
EV = {e["id"]: e for e in LIB["events"]}
D = 10                                  # 경로의 사건일 자리(0번 = D-10)

def low(p):
    t = p[D:]; k = min(range(len(t)), key=lambda i: t[i]); return t[k], k

def median(v):
    v = sorted(v); n = len(v)
    return None if not n else (v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2)

IDS = ("E03", "E04", "E05")
print("사건  시장     첫날    바닥(D+k)       +20일   +60일  바닥→+60일 자리")
for i in IDS:
    for key, nm in (("spx", "S&P500"), ("kospi", "KOSPI ")):
        p = EV[i][key]; lo, k = low(p); d60 = p[D + 60]
        up = ((1 + d60 / 100) / (1 + lo / 100) - 1) * 100     # 바닥에서 60일 자리까지 오른 폭
        print(f"{i}   {nm}  {p[D]:+6.1f}  {lo:+6.1f}(D+{k:<2})  {p[D+20]:+6.1f}  {p[D+60]:+6.1f}   {up:+6.1f}%")
print()
print("유형별 사건 수(검수됨, 경로 있음)와 같은 유형의 +20일:")
for i in IDS:
    e = EV[i]
    same = [z for z in LIB["events"] if z["type"] == e["type"] and z["id"] != e["id"] and z["spx"] and z["review"] == "ok"]
    vals = [z["spx"][D + 20] for z in same]
    m = median(vals)
    print(f"{i} 유형={e['type']:<6} 같은 유형 {len(same)}건, 중앙 +20일 {'—' if m is None else f'{m:+.1f}%'}")
    for z in same:
        print(f"      {z['id']} {z['date']} +20일 {z['spx'][D+20]:+.1f}%  +60일 {z['spx'][D+60]:+.1f}%")
print()
p, v = EV["E05"]["spx"], EV["E05"]["vix"]
print("E05 첫 닷새 S&P500:", " ".join(f"{p[D+k]:+.1f}" for k in range(6)), "/ VIX:", " ".join(f"{v[D+k]:.1f}" for k in range(6)))
print(f"E05 경로의 VIX 최고: {max(v[D:]):.1f} (D+{v[D:].index(max(v[D:]))})")
print()
print("E04 미 10년물: +5일 {:+.0f}bp, +20일 {:+.0f}bp, +60일 {:+.0f}bp".format(EV["E04"]["ust"][15], EV["E04"]["ust"][30], EV["E04"]["ust"][70]))
