# B11 금리 충격: bnd_rate_shock.html:29 의 가격 대용 식을
# 옮기고, 가정한 액면 채권의 실제 재평가와 견준다.
import os, sys, json
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch12/out/ 의"
          " 출력 파일을 읽으면 된다.")
    sys.exit(2)
C = json.loads((Path(os.environ["AIPORT_ROOT"])
                / "site2/analysis_src/securities"
                / "data/bond/curve.json")
               .read_text(encoding="utf8"))
T, DUR = C["tenors"], C["duration"]

def chg(x, bp, cv):      # −D·Δy (+ ½·D²·Δy²), 결과 %
    dy, d = bp / 1e4, DUR[str(x)]
    return (-d * dy + (.5 * d * d * dy * dy if cv else 0)) * 100

print("만기 D    +25  +100 볼록성 | 63일 최대 상승  대용값")
for x in T:
    c = C["change"][str(x)]; w = c["worst_rise63_bp"]
    print(f"{x:2d}Y {DUR[str(x)]:4.1f} {chg(x, 25, 0):+5.2f}"
          f" {chg(x, 100, 0):+5.1f} {chg(x, 100, 1):+6.1f} |"
          f" {w:+6.1f} {c['worst_rise63_date']}"
          f" {chg(x, w, 0):+5.1f}")

def price(cpn, y, n):    # 연 1회 이자, 액면 100
    return (sum(cpn * 100 / (1 + y) ** t
                for t in range(1, n + 1))
            + 100 / (1 + y) ** n)

def mod_dur(y, n):       # 액면 채권의 수정 듀레이션
    p = price(y, y, n)
    mac = (sum(t * y * 100 / (1 + y) ** t
               for t in range(1, n + 1))
           + n * 100 / (1 + y) ** n) / p
    return mac / (1 + y)

print("\n가정한 액면 채권에 +100bp: 1차 / 볼록성 / 재평가")
for n, y in ((2, .025), (10, .03), (30, .035)):
    md = mod_dur(y, n)
    full = (price(y, y + .01, n) / 100 - 1) * 100
    print(f"  {n:2d}년 {y:.1%} D={md:5.2f}: {-md:+6.1f}"
          f" {-md + .5 * md * md / 100:+6.1f} {full:+6.1f}")
