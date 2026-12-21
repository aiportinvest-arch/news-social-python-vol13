"""15장: 꼬리위험(D3·E2)을 돈으로 바꾸고, 함께 하락한 날과
환율 상관(E3)을 자료 파일에서 다시 센다."""
import json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없습니다. 사이트 소스가 없으면 "
          "ch15/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
D = (Path(os.environ["AIPORT_ROOT"])
     / "site2/analysis_src/commodities/data")
def load(s, n):
    t = (D / s / f"{n}.json").read_text(encoding="utf-8")
    return json.loads(t)
BR = {"KODEX": "A", "TIGER": "B", "KIWOOM": "C", "RISE": "D"}
def nm(k):              # 운용사 상표 대신 기호
    for b, x in BR.items():
        if k.startswith(b):
            return f"{k[len(b):]}({x})"
    return k

AMT = 10_000_000        # 보유 금액 칸(원화 계열 기본값)
for s, k in (("cm_metal", "GOLD"), ("cm_fx", "USDKRW"),
             ("cm_fx", "TIGERJPYF")):
    a = load(s, "risk")["assets"][k]
    won = lambda x: f"{AMT * x:,.0f}"    # tail.html 49줄
    print(f"{nm(k)}: VaR95 {won(a['var95'])}"
          f"  CVaR95 {won(a['cvar95'])}  VaR99 {won(a['var99'])}")
    print(f"  변동성 {a['vol365']:.1%} 최대 낙폭 {a['mdd']:.1%}"
          f" 지금 {a['cur_dd']:.1%}")
    print(f"  최악의 날 {a['worst_day']:.1%} {a['worst_day_date']}"
          f" 최악의 주 {a['worst_week']:.1%}")

for s in ("cm_metal", "cm_fx"):
    c = load(s, "crash")
    y = {k: v for k, v in c["days_half_or_more_by_year"].items()
         if v}
    print(f"\n{s} 문턱 {c['threshold']:.0%}, 절반 이상 하락한 날: {y}")
    for d in c["top_days"][:2]:
        print(f"  {d['date']} 비중 {d['share']:.1%}"
              f" 기준 {d['ref']:+.1%} 계열 {d['n']}개")

co = load("cm_fx", "corr")
A = co["assets"]
i, j = A.index("USDKRW"), A.index("TIGERJPYF")
for key, lab in (("m90", "63거래일"), ("m365", "252거래일")):
    m = co[key]
    pr = [(m[a][b], A[a], A[b]) for a in range(len(A))
          for b in range(a + 1, len(A)) if m[a][b] is not None]
    avg = sum(v for v, *_ in pr) / len(pr)
    same = [v for v, a, b in pr if "Inv" not in a + b]
    print(f"\n{lab}: {len(pr)}쌍 평균 {avg:+.2f},"
          f" 최저 {min(pr)[0]:+.2f}")
    print(f"  인버스 뺀 {len(same)}쌍 평균"
          f" {sum(same) / len(same):+.2f}")
    print(f"  원/달러–엔 선물 {m[i][j]:+.2f}")
RV = co["rolling_vs_ref"]
v = [x for x in RV["KODEXUSDF"] if x is not None]
print(f"\n이동 상관 선택 계열 {len(RV)}개,"
      f" 엔 선물 포함 {'TIGERJPYF' in RV}")
print(f"USDF(A) 63일 이동 상관 {min(v):.2f}~{max(v):.2f}")
