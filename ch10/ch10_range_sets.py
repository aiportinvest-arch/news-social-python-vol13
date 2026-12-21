# case_worker/range_engine.py 의 one_set 을 직접 돌린다.
# 말 모델 없이 상태 조건만 손으로 넣는다(네트워크 없음).
import os, sys, json
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch10/out/ 의"
          " 출력 파일을 읽으면 된다.")
    sys.exit(2)
CW = Path(os.environ["AIPORT_ROOT"]) / "case_worker"
sys.path.insert(0, str(CW))
import pandas as pd
import range_engine as RG

j = json.loads((CW / "pack/series.json")
               .read_text(encoding="utf8"))
ser = lambda o: pd.Series(o["v"],
                          index=pd.to_datetime(o["d"]))
class D: pass             # topic_worker.Data 흉내
D.A = {k: ser(v) for k, v in j["asset"].items()}
D.R = {k: ser(v) for k, v in j["reg"].items()}
hy = D.R["hy"].index
print("hy 자료", hy[0].date(), "~", hy[-1].date())

rc = RG.RangeCalc(D)
print("기준일", rc.asof, "· 배율 k",
      [round(x, 2) for x in rc.k_now])
def f(m, op, thr):
    q = {"metric": m, "op": op, "thr": thr}
    return RG.mask_of(rc.S, q)
dd20 = f("dd", "<=", -20)
cases = [("모든 날", []), ("낙폭 -20% 이하", [dd20]),
         ("+ VIX 30 이상", [dd20, f("vix", ">=", 30)]),
         ("금리차 0 이하", [f("curve", "<=", 0)]),
         ("하이일드 6 이상", [f("hy", ">=", 6)])]
for name, ms in cases:
    o = rc.one_set(ms, name)
    print(f"[{name}] 참인 날 {o['days']} 사례 {o['n']}")
    if o.get("empty"): print("   범위 없음"); continue
    e, c = o["end"], o["cov"]
    print(f"   {o['first']}~{o['last']}"
          f"{' (적음)' if o['thin'] else ''}")
    print(f"   +60일 중앙 {e['med']:+.1f}%"
          f" 띠 {e['lo']:+.1f}~{e['hi']:+.1f}"
          f" 보정 {e['alo']:+.1f}~{e['ahi']:+.1f}")
    print(f"   시험 {c['tests']} 포함률"
          f" {c['raw']} → {c['online']}")
res = {"sets": [rc.one_set([dd20], "낙폭 -20% 이하")]}
print(RG.template_sentence(res, 0, "ko"))
