"""13장: 상관(corr.json)과 시장 몫·고유 몫(stk_idio.json)을 읽는다.
종목 이름 대신 유형 이름을 쓴다."""
import json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없습니다. 사이트 소스가 없으면 "
          "ch13/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
S = Path(os.environ["AIPORT_ROOT"]) / "site2/analysis_src/securities/data"
load = lambda p: json.loads((S / p).read_text(encoding="utf-8"))
corr, crash = load("index/corr.json"), load("index/crash.json")

print(f"함께 하락한 날(문턱 {crash['threshold']*100:.0f}%):")
print(" ", crash["days_half_or_more_by_year"])
print("  상위 날의 비중 값:", sorted({d["share"] for d in crash["top_days"]}))
A = corr["assets"]
for key, name in (("m90", "63거래일"), ("m365", "252거래일")):
    m = corr[key]                      # corr.html 23~25줄: 위쪽 삼각형
    off = [(m[i][j], A[i], A[j]) for i in range(len(A))
           for j in range(i + 1, len(A)) if m[i][j] is not None]
    lo = min(off)
    print(f"{name}: 쌍 {len(off)}, 평균 {sum(v for v, *_ in off)/len(off):.2f},"
          f" 최저 {lo[0]:.2f} {lo[1]}–{lo[2]}")
RV, dates = corr["rolling_vs_ref"]["KTB"], corr["dates"]
print("KTB 63거래일 이동 상관:")
for d in ("2023-03-10", "2023-06-30", dates[-1]):
    print(f"  {d} {RV[dates.index(d)]:+.2f}")

meta, SI = load("stock/meta.json"), load("stock/stk_idio.json")
TYPE = {0: "반도체1", 1: "반도체2", 7: "금융1", 11: "금융2", 16: "금융3"}
keys = [a["base"] for a in meta["assets"]]   # 이름 대신 순서 번호로 고른다
first = next(i for i, v in enumerate(SI["avg_r2_weekly"]) if v is not None)
print(f"\n시장 몫 R²(%), {SI['window_trading_days']}거래일 창,"
      f" 첫 값 {SI['dates'][first]}")
print("주            평균" + "".join(f"{TYPE[p]:>7}" for p in TYPE))
for d in ("2022-10-28", "2023-03-10", "2023-03-24", SI["dates"][-1]):
    i = SI["dates"].index(d)
    row = "".join(f"{SI['assets'][keys[p]]['weekly'][i]*100:7.1f}" for p in TYPE)
    print(f"{d} {SI['avg_r2_weekly'][i]*100:6.1f}{row}")
print("frame(2023-03-10) =", SI["dates"].index("2023-03-10") - first)
for p, name in TYPE.items():
    a = SI["assets"][keys[p]]
    print(f"252일 {name}: R² {a['r2_252']*100:4.1f}%  베타 {a['beta_252']:.2f}"
          f"  고유 변동성 {a['idio_vol_252']*100:4.1f}%")
gap = max(abs(a["idio_vol_252"] - a["vol_252"] * (1 - a["r2_252"]) ** 0.5)
          for a in SI["assets"].values())
print(f"20종목: 고유 변동성 = 변동성 × √(1 − R²) 최대 오차 {gap:.4f}")
