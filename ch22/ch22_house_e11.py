# ch22_house_e11.py — 금리 뒤 집값(A9) 화면이 쓰는 월 자료로 E11 앞뒤 집값과 금리를 다시 읽고,
# 화면의 pairs()·fit() 을 파이썬으로 옮겨 기울기를 다시 구한다. 박물관 E11·E14 카드와 사모 순자산도 찍는다.
# 읽는 파일: research/assets/site_data.js, out/event_library.json, private/data/{pf,kr}.json
import os, sys, json
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch22/out/ch22_house_e11.txt 를 읽으면 된다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
s = (ROOT / "site2" / "analysis_src" / "research" / "assets" / "site_data.js").read_text(encoding="utf-8")
SD = json.loads(s[s.index("{"): s.rindex("}") + 1])
H = SD["house_kr"]
M, SEOUL, NAT, MORT, BASE = H["m"], H["reg"]["서울"], H["nat"], H["mort"], H["base"]
print("자료:", M[0], "~", M[-1], f"({len(M)}개월), 지역 {len(H['reg'])}곳")

i0 = M.index("202212")            # 발표 전달
print("\n[1] E11(2023-01-03) 앞뒤 달별 변화(전달 대비)와 누적(2022년 12월 = 0)")
print("  달      서울     전국     서울누적  전국누적  주담대신규  기준금리")
for i in range(M.index("202211"), M.index("202307") + 1):
    ds = (SEOUL[i] / SEOUL[i - 1] - 1) * 100
    dn = (NAT[i] / NAT[i - 1] - 1) * 100
    cs = (SEOUL[i] / SEOUL[i0] - 1) * 100
    cn = (NAT[i] / NAT[i0] - 1) * 100
    print(f"  {M[i]}  {ds:+6.2f}%  {dn:+6.2f}%  {cs:+7.2f}%  {cn:+7.2f}%   {MORT[i]:.2f}%     {BASE[i]:.2f}%")
stop = next(M[i] for i in range(i0 + 1, len(M)) if SEOUL[i] >= SEOUL[i - 1])
print("  서울이 처음 전달보다 오르거나 같은 달:", stop)
nat_low = min(range(i0, i0 + 13), key=lambda i: NAT[i])
print(f"  전국 누적 최저: {M[nat_low]} {(NAT[nat_low] / NAT[i0] - 1) * 100:+.2f}%")
d23 = M.index("202312")
print(f"  2023년 12월 서울 누적: {(SEOUL[d23] / SEOUL[i0] - 1) * 100:+.2f}%")
j = M.index("202306")
print(f"  주담대 신규 금리 2022-12 → 2023-06: {MORT[j] - MORT[i0]:+.2f}%p, 기준금리 2023-01 변화 {BASE[i0 + 1] - BASE[i0]:+.2f}%p")


def pairs(v, w, rate):                # housecycle.html pairs(): (직전 w달 금리 변화, 다음 w달 집값 변화)
    return [(rate[i] - rate[i - w], (v[i + w] / v[i] - 1) * 100) for i in range(w, len(v) - w)
            if None not in (rate[i - w], rate[i], v[i], v[i + w])]


def fit(P):                           # housecycle.html fit(): 최소제곱 기울기와 설명력
    n = len(P); mx = sum(p[0] for p in P) / n; my = sum(p[1] for p in P) / n
    sxy = sum((x - mx) * (y - my) for x, y in P)
    sxx = sum((x - mx) ** 2 for x, _ in P); syy = sum((y - my) ** 2 for _, y in P)
    return sxy / sxx, sxy * sxy / (sxx * syy), n

print("\n[2] 화면 결론 문장의 기울기(금리 1%p당 다음 기간 집값 변화)")
for reg in ("서울", "경기"):
    for w in (6, 12):
        b, r2, n = fit(pairs(H["reg"][reg], w, MORT))
        print(f"  {reg} {w:2d}개월: {b:+.1f}% (n={n}, 설명력 {r2 * 100:.0f}%)")

print("\n[3] 박물관 '부동산·사모' 유형 카드")
EV = json.loads((ROOT / "out" / "event_library.json").read_text(encoding="utf-8"))["events"]
for e in [x for x in EV if x["type"] == "re"]:
    r = e["reg"]
    other = [x for x in EV if x["type"] == "re" and x["id"] != e["id"]][0]
    print(f"  {e['id']} {e['date']} {r['rate']}·{r['vol']}·{r['cycle']} | 10년물+5일 {e['ust'][15]:+.0f}bp | "
          f"S&P +20일 {e['spx'][30]:+.2f}% +60일 {e['spx'][70]:+.2f}% | 유형 중앙값 +20일 {other['spx'][30]:+.2f}%({other['id']} 한 건)")
for k in ("E14", "X05"):
    p = [x for x in EV if x["id"] == k][0]["spx"]
    lo = min(range(10, 71), key=lambda i: p[i])
    print(f"  {k} S&P500 가장 깊은 날 +{lo - 10}거래일 {p[lo]:+.2f}%, +60거래일 {p[70]:+.2f}%")

print("\n[4] 사모 부동산 펀드 순자산(미국 보고 기준 십억 달러 · 국내 조원)")
P = ROOT / "site2" / "analysis_src" / "private" / "data"
pf = json.loads((P / "pf.json").read_text(encoding="utf-8")); q = pf["quarters"]; i = q.index("2022Q3")
nav, n = pf["types"]["re"]["nav"], pf["types"]["re"]["n"]
print(f"  미국 {q[i]}→{q[i + 1]}: 순자산 {nav[i]:.0f}→{nav[i + 1]:.0f} ({(nav[i + 1] / nav[i] - 1) * 100:+.1f}%), "
      f"펀드 수 {n[i]:.0f}→{n[i + 1]:.0f} ({(n[i + 1] / n[i] - 1) * 100:+.1f}%), 펀드당 {((nav[i + 1] / n[i + 1]) / (nav[i] / n[i]) - 1) * 100:+.1f}%")
kr = json.loads((P / "kr.json").read_text(encoding="utf-8"))["nav"]; m, a = kr["months"], kr["private"]["부동산"]
x, y = a[m.index("2022-11")], a[m.index("2023-11")]
print(f"  국내 2022-11 {x:.1f} → 2023-11 {y:.1f} ({(y / x - 1) * 100:+.1f}%)")