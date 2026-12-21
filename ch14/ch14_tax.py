"""14장: 취득세(C4)와 전월세·보증금(C5)을 파이썬으로
옮기고, 사이트 엔진(tax_kr.js)을 node 로 돌린 값과 맞춘다."""
import json, os, subprocess, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없습니다. 사이트 소스가 없으면 "
          "ch14/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
E = (Path(os.environ["AIPORT_ROOT"])
     / "site2/analysis_src/property/assets/engine")
raw = json.loads((E / "rules_kr.json")
                 .read_text(encoding="utf-8"))
R = {k: o["v"] for k, o in raw["values"].items()}
print("규칙표:", raw["asof"])

def acq(price, area, h, adj, tmp):   # tax_kr.js 9~38줄
    a, s = R["acqTaxHousing"], R["acqTaxSurcharge"]
    sur = None
    if h == 2 and adj and not tmp: sur = s["adjusted2Pct"]
    elif h >= 3 and adj: sur = s["adjusted3Pct"]
    elif h == 3: sur = s["nonAdjusted3Pct"]
    elif h >= 4: sur = s["nonAdjusted4Pct"]
    if sur is None:
        if price <= a["lowMax"]: rate = a["lowRatePct"]
        elif price > a["highMin"]: rate = a["highRatePct"]
        else: rate = round((price / 1e8 * 2 / 3 - 3) * 1e4) / 1e4
        edu = rate * R["acqEduRatio"]
        nong = R["acqNongteukPct"] if area > 85 else 0
    else:
        rate = sur
        edu = (s["baseGeneralPct"] - 2) * 0.2
        nong = (rate - 2) * 0.1 if area > 85 else 0
    return rate, [round(price * p / 100)
                  for p in (rate, edu, nong)]

CASES = [(9e8, 84, 1, True, False), (9e8, 84, 2, False, False),
         (9e8, 84, 2, True, False), (9e8, 84, 2, True, True),
         (9e8, 102, 2, True, False), (7.5e8, 84, 1, False, False)]
JS = """import * as T from %s;
import { loadRules } from %s;
const R = loadRules(JSON.parse(process.argv[1]));
const C = JSON.parse(process.argv[2]);
console.log(JSON.stringify(C.map(([p, a, h, j, t]) =>
  T.acquisitionTax({ price: p, areaM2: a, houses: h,
    adjusted: j, temporary2: t }, R).total)));"""
src = JS % (json.dumps((E / "tax_kr.js").as_uri()),
            json.dumps((E / "rules.js").as_uri()))
run = subprocess.run(
    ["node", "--input-type=module", "-e", src,
     json.dumps(raw), json.dumps(CASES)],
    capture_output=True, text=True, check=True)
node = json.loads(run.stdout)

print("\n경우             세율 취득+교육+농특=합계 node")
for (p, ar, h, adj, t2), js in zip(CASES, node):
    rate, parts = acq(p, ar, h, adj, t2)
    tot = sum(parts)
    name = (f"{p / 1e8:.1f}억 {ar}㎡ {h}주택"
            + (" 조정" if adj else "") + (" 일시" if t2 else ""))
    nums = "+".join(f"{x / 1e4:,.0f}" for x in parts)
    same = "같음" if js == tot else "다름"
    print(f"{name:<16}{rate:3.0f}%  {nums}={tot / 1e4:,.0f}  {same}")

cap = R["jeonseConversionCap"]
base = 3.0                           # kr_ecos.json 기준금리
top = min(cap["maxPct"], base + cap["spreadPct"])
print(f"\nC5 전환율 상한 min(10, {base}+2) = {top}%")
for cv in (4.33, 5.0, 5.33, 6.33):  # kr.js jeonseToWolse
    w = (4e8 - 5e7) * cv / 100 / 12
    print(f"  전세 4억·보증금 5천만, {cv:4.2f}% → 월 {w / 1e4:.1f}만")
for price, sen in ((6e8, 0), (6e8, 1e8), (6e8, 1.5e8),
                   (5.4e8, 0)):     # kr.js depositSafety
    r = (sen + 4e8) / price * 100
    sig = ("위험" if r >= 90 else "주의" if r >= 80
           else "비교적 안전")
    print(f"  시세 {price / 1e8:.1f}억 보증금 4억 선순위"
          f" {sen / 1e8:.1f}억 → {r:.1f}% {sig}")
