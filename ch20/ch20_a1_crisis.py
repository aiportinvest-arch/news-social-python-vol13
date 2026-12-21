# ch20_a1_crisis.py - '증시·기업' 이슈 미리 채움(실적·AI 충격 + 금융 위기·급락, S&P 500, 20거래일)의
# A1 표를 다시 만든다. '실적·AI 충격' 같은 확장 종류(NS_EV)는 빌드가 site2/ext15.py 의 A4_TYPES 와
# out/event_library.json 으로 만들므로, ext15.py 를 실행하지 않고 ast 로 A4_TYPES 만 뽑는다.
import os, sys, json, ast
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없습니다. 사이트 소스가 없으면 ch20/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
t = (ROOT / "site2/analysis_src/research/assets/market_data.js").read_text(encoding="utf-8")
MK = json.loads(t[t.index("=") + 1:].strip().rstrip(";"))
LIB = json.loads((ROOT / "out/event_library.json").read_text(encoding="utf-8"))
tree = ast.parse((ROOT / "site2/ext15.py").read_text(encoding="utf-8"))
A4 = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "A4_TYPES")
byid = {e["id"]: e for e in LIB["events"]}
ns_ev = [[byid[i]["date"], k, byid[i]["ko"]] for k, (nm, ids) in A4.items() for i in ids if byid[i]["review"] == "ok"]
EVS = [e[:3] for e in MK["ev"]] + ns_ev                 # watch.js W.events(): MK.ev + NS_EV.ev
NAME = {**{k: v["ko"] for k, v in MK["evt"].items()}, **{k: v[0][0] for k, v in A4.items()}}
DATES, S = MK["long"]["dates"], MK["long"]["s"]

def ret(key, d, win):            # A1: 사건 전날 종가 -> 사건일부터 win번째 거래일
    i = next(j for j, x in enumerate(DATES) if x >= d); a, b = S[key][i - 1], S[key][i + win - 1]
    return (b - a) * 100 if key == "tnx" else (b / a - 1) * 100

def med(a):
    b = sorted(a); n = len(b); return b[n // 2] if n % 2 else (b[n // 2 - 1] + b[n // 2]) / 2

def table(types, win=20):
    rows = sorted([e for e in EVS if e[1] in types], key=lambda e: e[0], reverse=True)
    out = [(e, ret("spx", e[0], win), ret("usdkrw", e[0], win), ret("tnx", e[0], win)) for e in rows]
    return out

rows = table({"ns_earn", "crisis"})
print("날짜        종류            S&P 500   원/달러   미 10년물")
for e, s, k, u in rows:
    print(f"{e[0]}  {NAME[e[1]]:<10}  {s:+7.2f}%  {k:+6.2f}%  {u:+5.0f}bp")   # 사건 이름 열은 싣지 않는다(실명 포함)
for j, lab in ((1, "S&P 500"), (2, "원/달러")):
    v = [r[j] for r in rows]
    shown = [round(x, 1) for x in v]                  # 화면에 보이는 소수 한 자리
    print(f"{lab}: n={len(v)} 중앙 {med(v):+.2f} (화면 표기 {med(v):+.1f}), 오른 비율 {sum(x > 0 for x in v)/len(v):.1%}, "
          f"화면 숫자로 센 비율 {sum(x > 0 for x in shown)/len(v):.1%}, 최악 {min(v):+.1f}")
v = [r[1] for r in rows]; amt = 10_000_000
print(f"1,000만 원 기준: 중앙 {amt*med(v)/100:+,.0f}원, 최악 {amt*min(v)/100:+,.0f}원")
c = [r[1] for r in table({"crisis"})]
print(f"'금융 위기·급락'만: n={len(c)} 중앙 {med(c):+.1f}%, 오른 비율 {sum(x > 0 for x in c)/len(c):.0%}")
dup = sorted({e[0] for e in EVS if e[1] == "crisis"} & {e[0] for e in EVS if e[1] == "ns_fxint"})
print(f"'금융 위기·급락'과 '환율 개입·충격'에 함께 든 날: {dup}")
print(f"NS_EV 확장 종류 {len(A4)}개, 사건 {len(ns_ev)}건 / 환율 개입·충격 = {[e[0] for e in ns_ev if e[1]=='ns_fxint']}")
