"""16장: 위험 표·낙폭·꼬리위험(F1·F3·F4)을
공개 일 종가(lab.json)와 자료 파일로 다시 잰다."""
import json, math, os, sys
from datetime import date
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없습니다. 사이트 소스가"
          " 없으면 ch16/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
D = (Path(os.environ["AIPORT_ROOT"])
     / "site2/analysis_src/crypto/data")
def load(n):
    t = (D / f"{n}.json").read_text(encoding="utf-8")
    return json.loads(t)
meta, lab = load("meta"), load("lab")
R, DD = load("risk")["assets"], load("drawdowns")["assets"]
crash = load("crash")
print(f"기준일 {meta['asof']}, 자산 {len(meta['assets'])}개,"
      f" 종가 {len(lab['dates'])}일")

def vol(c, n):      # 로그수익률 표준편차(n−1) × √365
    r = [math.log(c[i] / c[i - 1])
         for i in range(len(c) - n, len(c))]
    m = sum(r) / n
    s2 = sum((x - m) ** 2 for x in r) / (n - 1)
    return math.sqrt(s2 * 365)

print("\n변동성 30·90·365일 (다시 잰 값 / risk.json)")
for k in ("BTC", "ETH"):
    c, a = lab["assets"][k]["c"], R[k]
    mine = [f"{vol(c, n):.2%}" for n in (30, 90, 365)]
    site = [f"{a[f'vol{n}']:.2%}" for n in (30, 90, 365)]
    print(k, *mine, "/", *site)
    print(f"  최대 낙폭 {a['mdd']:.1%}, 지금 {a['cur_dd']:.1%}")

for k in ("BTC", "ETH"):
    e = [x for x in DD[k] if x["peak"] == "2021-11-08"][0]
    print(f"{k} 2021-11-08 → {e['trough']} {e['depth']:.0%}"
          f" ({e['to_trough_days']}일)")
    print(f"    회복 {e['recovered']} ({e['recovery_days']}일)")
du = max(e["days_under"] for e in DD["BTC"])
gap = date(2024, 3, 4) - date(2024, 1, 10)
print(f"BTC 물속 최장 {du}일, E10→회복 {gap.days}일")

names = [a["base"] for a in meta["assets"]]  # 거래대금 순
pts = [k for k in names[:30] if R[k]["vol365"] is not None
       and R[k]["ret1y"] is not None]        # risk.html:49
neg = sum(R[k]["ret1y"] < 0 for k in pts)
print(f"\n패널 02: 상위 {len(pts)}개 중 {neg}개 1년 손실")
eps = [e for k in names for e in DD[k] if e["depth"] <= -0.3]
rec = sorted(e["recovery_days"] for e in eps
             if e["recovery_days"] is not None)
h = (len(rec) - 1) * 0.5; i = int(h)
med = rec[i] + (rec[i + 1] - rec[i]) * (h - i)
left = (len(eps) - len(rec)) / len(eps)
print(f"회복 패널: {len(eps)}번, 미회복 {left:.0%},"
      f" 중앙값 {med}일")

b = R["BTC"]
print("\nBTC 보유 10,000달러:", *[
    f"{x} {b[x] * 1e4:,.0f}" for x in ("var95", "cvar95",
                                       "var99")])
print(f"  최악의 날 {b['worst_day']:.1%}"
      f" {b['worst_day_date']}, 주 {b['worst_week']:.1%}")
y = crash["days_half_or_more_by_year"]
top = sorted(y.items(), key=lambda kv: -kv[1])[:4]
print(f"\n함께 하락(문턱 {crash['threshold']:.0%}) 연도:")
print(" ", top)
for d in crash["top_days"]:
    if d["date"] in ("2020-03-12", "2021-05-19",
                     "2022-05-09", "2022-05-11"):
        print(f"  {d['date']} {d['share']:.1%}"
              f"  BTC {d['btc']:+.1%}  {d['n']}개")
