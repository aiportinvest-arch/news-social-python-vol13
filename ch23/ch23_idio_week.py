# ch23_idio_week.py — 시장 몫과 고유 몫(B8) 화면의 자료로 E12 주의 변화를 본다.
# 읽는 파일: securities/data/stock_us/stk_idio.json, research/assets/holdings_data.js(보유 종목 화면 A11)
# 종목 이름은 찍지 않는다: '사건 주에 시장 몫이 가장 크게 떨어진 종목'을 종목 A 라고 부른다.
import os, sys, json
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch23/out/ch23_idio_week.txt 를 읽으면 된다.")
    sys.exit(2)
SI = json.loads((Path(os.environ["AIPORT_ROOT"]) / "site2" / "analysis_src" / "securities" / "data" / "stock_us" / "stk_idio.json").read_text(encoding="utf-8"))
D, A, AVG = SI["dates"], SI["assets"], SI["avg_r2_weekly"]
print("기준일", SI["asof"], "· 창", SI["window_trading_days"], "거래일 · 종목", len(A), "개 · 주", len(D), "개")


def r2(k, d):
    return A[k]["weekly"][D.index(d)]


def week_drop(d0, d1):
    ch = [(r2(k, d1) - r2(k, d0), k) for k in A if r2(k, d0) is not None and r2(k, d1) is not None]
    ch.sort()
    return ch


# E12(2022-10-27, 목) 가 든 주 = 2022-10-28 로 끝나는 주
ch = week_drop("2022-10-21", "2022-10-28")
A_KEY = ch[0][1]
print("\n[1] 사건 주(10-21 → 10-28) 시장 몫 변화가 큰 순서(상위 3, 이름 대신 순번)")
for n, (v, k) in enumerate(ch[:3], 1):
    print(f"  {n}번째  {v * 100:+.2f}%p")
print(f"  20종목 중 시장 몫이 내려간 종목 수: {sum(1 for v, _ in ch if v < 0)}")

print("\n[2] 종목 A(1번째)의 시장 몫·고유 몫과 20종목 평균 시장 몫")
for d, lab in (("2022-10-21", "사건 전 주"), ("2022-10-28", "사건 주"), ("2022-11-25", "4주 뒤"), ("2023-01-27", "13주 뒤")):
    v = r2(A_KEY, d)
    print(f"  {d} {lab:6}  시장 몫 {v * 100:6.2f}%  고유 몫 {(1 - v) * 100:6.2f}%  20종목 평균 {AVG[D.index(d)] * 100:6.2f}%")

print("\n[3] E13(2023-11-17, 금) 주: 20종목 평균 시장 몫", " → ".join(f"{d} {AVG[D.index(d)] * 100:.2f}%" for d in ("2023-11-10", "2023-11-17")))
ch13 = week_drop("2023-11-10", "2023-11-17")
print(f"  사건 주 개별 변화 범위: {ch13[0][0] * 100:+.2f}%p ~ {ch13[-1][0] * 100:+.2f}%p")

print("\n[4] 보유 종목 화면(A11)의 고유 변동: metrics.js:28 의 idio = √max(0.0025, vol² − β²·시장vol²)")
s = (Path(os.environ["AIPORT_ROOT"]) / "site2" / "analysis_src" / "research" / "assets" / "holdings_data.js").read_text(encoding="utf-8")
HD = json.loads(s[s.index("{"): s.rindex("}") + 1])
for k in ("KODEX200", "TIGERUS500", "BTC"):
    a = HD["assets"][k]; mv = HD["mkt"]["us" if a["g"] in ("us", "cry") else "kr"]["vol"]
    idio = max(0.0025, a["vol"] ** 2 - a["bm"] ** 2 * mv ** 2) ** 0.5
    print(f"  {a['n']:16} 연변동성 {a['vol'] * 100:5.1f}%  베타 {a['bm']:.2f}  시장 {mv * 100:4.1f}%  → 고유 {idio * 100:5.1f}%")