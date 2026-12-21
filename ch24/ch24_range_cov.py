# ch24_range_cov.py - 사례 비교실 범위 엔진(case_worker/range_engine.py)의 RangeCalc 를
# 워커가 싣는 시세 묶음(case_worker/pack/series.json)으로 직접 돌려 포함률을 다시 잰다.
# 9B 모델·네트워크는 쓰지 않는다. 요인은 guard() 를 거친 모양으로 손으로 넣는다.
import importlib.util, json, os, sys, time
from pathlib import Path
import numpy as np, pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없습니다. 사이트 소스가 없으면 ch24/out/ 의 출력 파일을 읽으면 된다."); sys.exit(2)
CW = Path(os.environ["AIPORT_ROOT"]) / "case_worker"
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("range_engine", CW / "range_engine.py")
RG = importlib.util.module_from_spec(spec); spec.loader.exec_module(RG)   # 모듈은 정의만 한다(호출 없음)

j = json.loads((CW / "pack/series.json").read_text(encoding="utf8"))
mk = lambda o: pd.Series(o["v"], index=pd.to_datetime(o["d"]), dtype=float)
class D:                                        # topic_worker.Data 중 RangeCalc 가 쓰는 A·R 만
    A = {k: mk(v) for k, v in j["asset"].items()}
    R = {k: mk(v) for k, v in j["reg"].items()}

rc = RG.RangeCalc(D)
print(f"자료 기준일 {rc.asof}, 거래일 {rc.n}, 60일 결과가 있는 날 {int(rc.ok.sum())}")
print(f"기준선 시험점(20거래일 솎음) {len(rc.bidx)}개 중 시험 {len(rc.bT)}개, 지금 배율 k_now = {rc.k_now}")
print(f"지금 상태: {rc.now}")

def show(S):
    c = S.get("cov") or {}
    print(f"\n[{S['name']}] 사례 {S['n']}번(조건 만족 {S.get('days')}일), 얇음={S['thin']}")
    if S.get("empty"): print("  사례 3번 미만 -> 범위 없음"); return
    E = S["end"]
    print(f"  +60일 중앙 {E['med']:+.1f}%, 10~90% {E['lo']:+.1f}% ~ {E['hi']:+.1f}%, 보정 {E['alo']:+.1f}% ~ {E['ahi']:+.1f}%")
    if c.get("raw") is None: print(f"  시험 {c.get('tests')}개: 포함률 없음"); return
    print(f"  시험 {c['tests']}개(독립 약 {c['eff']}개): 보정 전 {c['raw']}% {c['raw_ci']}, 보정 후 {c['online']}% {c['online_ci']}")
    print(f"  아래로 벗어남 {c['miss_lo']}%, 위로 {c['miss_hi']}%")

f = lambda lab, m, op, thr: {"kind": "state", "label": lab, "metric": m, "op": op, "thr": thr, "event_type": None, "phrase": ""}
parsed = RG.guard({"factors": [f("1년 고점 대비 -20% 이하", "dd", "<=", -22), f("VIX 30 이상", "vix", ">=", 30)]})
print("\nguard 결과(격자 밖 -22 는 가장 가까운 격자값으로):", [(x["metric"], x["op"], x["thr"]) for x in parsed["factors"]])
res = rc.compute(parsed, {})
for S in res["sets"]: show(S)
print("\n문구 틀(template_sentence, 모든 날):")
print(" ", RG.template_sentence(res, 0, "ko"))
