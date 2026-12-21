# ch17_formpf.py - 사모 유형 개요(G1)·모금·규모 동향(G2)의 숫자를 화면 자료에서 다시 구한다.
# borrow_pct 는 비율(0.057 = 5.7%)로 저장되어 있다.
# 읽는 자료: AIPORT_ROOT/site2/analysis_src/private/data/pf.json(SEC Form PF 통계 파생),
#            kr.json(금융위원회 펀드 순자산 파생). 단위: pf 는 십억 달러(B), kr 은 조 원.
import os, sys, json
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없습니다. 사이트 소스가 없으면 ch17/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
DATA = Path(os.environ["AIPORT_ROOT"]) / "site2/analysis_src/private/data"
PF = json.loads((DATA / "pf.json").read_text(encoding="utf-8"))
KR = json.loads((DATA / "kr.json").read_text(encoding="utf-8"))
Q = PF["quarters"]

def last_i(a):                   # pages.js lastI: 마지막으로 값이 있는 자리
    return max(i for i, x in enumerate(a) if x is not None)

def usd(b):                      # 십억 달러 -> 화면식 표기(1,000B 이상은 조 달러)
    return f"{b/1000:.1f}조 달러" if b >= 1000 else f"{b:.1f}B달러"

print(f"Form PF 기준 분기 {PF['asof']}, 분기 수 {len(Q)} ({Q[0]} ~ {Q[-1]})")
for key, nm in (("pe", "사모주식"), ("re", "부동산"), ("abs", "증권화자산")):
    T = PF["types"][key]; i = last_i(T["n"])
    print(f"{nm:<6} 펀드 {int(T['n'][i]):>6,}개  순자산 {usd(T['nav'][i]):>10}  총자산 {usd(T['gav'][i]):>10}  차입 비율 {T['borrow_pct'][i] * 100:.1f}%")
print()
print("부동산·사모주식 순자산, 환매 제한 사건(E14, 2022-12-01) 앞뒤:")
re, pe = PF["types"]["re"]["nav"], PF["types"]["pe"]["nav"]
for q in ("2022Q2", "2022Q3", "2022Q4", "2023Q1", "2023Q2", "2023Q3", "2023Q4"):
    i = Q.index(q); print(f"  {q}  부동산 {usd(re[i]):>10}  사모주식 {usd(pe[i]):>10}")
a, b = re[Q.index("2022Q3")], re[Q.index("2022Q4")]
print(f"2022Q3 -> Q4 부동산 순자산 변화 {(b / a - 1) * 100:+.1f}%")
same = [(Q[i], re[i]) for i in range(1, len(Q)) if re[i] is not None and re[i] == re[i - 1]]
print(f"앞 분기와 값이 똑같은 분기(부동산): {len(same)}번 {[q for q, _ in same]}")
print()
nav = KR["nav"]; P = nav["private"]; m = nav["months"]
lp = lambda l: next(x for x in reversed(P[l]) if x is not None)
tot = lp("합계")
print(f"국내 사모펀드 순자산 기준일 {nav['asof']}, 월 {len(m)}개 ({m[0]} ~ {m[-1]})")
print(f"사모 PEF {lp('PEF'):.1f}조 원, 사모 합계 {tot:.1f}조 원, 비중 {lp('PEF') / tot * 100:.1f}%")
pef = [x for x in P["PEF"] if x is not None]
print(f"사모 PEF 1년 전 {pef[-13]:.1f}조 원 -> 지금 {pef[-1]:.1f}조 원, {(pef[-1] / pef[-13] - 1) * 100:+.1f}%")
ra = lp("부동산") + lp("특별자산")
print(f"실물자산 탭(부동산+특별자산) {ra:.1f}조 원, 비중 {ra / tot * 100:.1f}%")
big = max(range(1, len(pef)), key=lambda i: abs(pef[i] - pef[i - 1]))
print(f"사모 PEF 가장 큰 한 달 변화: {m[big - 1]} -> {m[big]} {pef[big - 1]:.2f} -> {pef[big]:.2f}조 원")
