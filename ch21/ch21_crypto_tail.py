# ch21_crypto_tail.py — 가상자산 화면(F4 꼬리위험·F7 국면·낙폭 기록)의 자료 파일에서 E09·E10 무렵 값을 꺼낸다.
# 읽는 파일: site2/analysis_src/crypto/data/{risk,crash,regime,drawdowns}.json
import os, sys, json
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch21/out/ch21_crypto_tail.txt 를 읽으면 된다.")
    sys.exit(2)
D = Path(os.environ["AIPORT_ROOT"]) / "site2" / "analysis_src" / "crypto" / "data"
load = lambda n: json.loads((D / f"{n}.json").read_text(encoding="utf-8"))
risk, crash, reg, dd = load("risk"), load("crash"), load("regime"), load("drawdowns")
pct = lambda x: f"{x * 100:+.2f}%"

print("[1] 꼬리위험 표의 비트코인 줄 (기준일", risk["asof"], ")")
b = risk["assets"]["BTC"]
for k, lab in (("var95", "20일 중 1일은 이보다 나쁨(VaR95)"), ("cvar95", "그 나쁜 날들의 평균(CVaR95)"),
               ("var99", "100일 중 1일(VaR99)"), ("worst_day", "최악의 날"), ("worst_week", "최악의 주")):
    print(f"  {lab:24} {pct(b[k])}" + (f" ({b['worst_day_date']})" if k == "worst_day" else ""))
print(f"  CVaR95 − VaR95 = {(b['cvar95'] - b['var95']) * 100:+.2f}%p")
print()

print("[2] '모두 함께 하락한 날들' (기준", crash["threshold"] * 100, "% 이하로 빠진 코인 비중)")
top = crash["top_days"]
for d in top:
    if d["date"] in ("2022-05-09", "2022-05-11", "2021-05-19"):
        print(f"  {d['date']}  비중 {d['share'] * 100:5.1f}%  BTC {d['btc'] * 100:+6.1f}%  코인 {d['n']:3d}개")
print(f"  코인 수 범위: {min(d['n'] for d in top)}~{max(d['n'] for d in top)}개")
full = [d["date"] for d in top if d["share"] >= 1.0]
print(f"  표의 {len(top)}일 중 비중 100%인 날: {len(full)}일 {full}")
print("  연도별 '절반 이상이 10% 넘게 빠진 날' 수:", crash["days_half_or_more_by_year"])
e9 = next(d for d in top if d["date"] == "2022-05-09")
print(f"  E09 당일 BTC {e9['btc'] * 100:+.1f}%: CVaR95보다 깊다 {e9['btc'] < b['cvar95']}, "
      f"최악의 날보다 얕다 {e9['btc'] > b['worst_day']}")
print()

print("[3] 주간 국면(F7): 자산", reg["asset"], "· 지금", reg["current"])
D_, L_, C_ = reg["dates"], reg["labels"], reg["avg_corr_weekly"]
for d in ("2022-05-01", "2022-05-08", "2022-05-15", "2024-01-07", "2024-01-14"):
    i = D_.index(d)
    print(f"  {d} 주  국면 {L_[i]:12} 상위 10개 평균 상관 {C_[i]:.2f}")
print()

print("[4] 박물관 사건을 품은 낙폭(고점→바닥, 바닥에서 회복까지 달력 일수)")
for k in ("BTC", "ETH"):
    for e in dd["assets"][k]:
        inside = [x for x, day in (("X22", "2021-05-19"), ("E09", "2022-05-09"), ("X24", "2022-11-11"))
                  if e["peak"] <= day <= e["trough"]]
        if inside:
            print(f"  {k} {e['peak']}→{e['trough']} {e['depth'] * 100:+.2f}% 바닥까지 {e['to_trough_days']}일 "
                  f"회복 {e['recovery_days']}일  안에 든 사건 {inside}")
