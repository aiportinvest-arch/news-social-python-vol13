# A6 한 줄 정리(recovery.html:32-35)와
# A7 섞기(analog.html:24-36)를 다시 계산한다.
import os, sys, json
from datetime import date
from pathlib import Path
from statistics import median

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch10/out/ 의"
          " 출력 파일을 읽으면 된다.")
    sys.exit(2)
A = (Path(os.environ["AIPORT_ROOT"])
     / "site2/analysis_src/research/assets")

def load_js(name, var):
    t = (A / name).read_text(encoding="utf8")
    t = t[t.index(var + "=") + len(var) + 1:]
    return json.loads(t.rstrip(" ;\n"))

def med(a):               # recovery.html:32
    b = sorted(a); n = len(b)
    m = b[n//2] if n % 2 else (b[n//2-1] + b[n//2]) / 2
    return int(m + .5)    # JS Math.round

SD = load_js("site_data.js", "window.SD")
en = SD["dd"]["cm_energy"]
eps = [e for es in en.values() for e in es
       if e["depth"] <= -0.30]
ok = [e for e in eps if e["recovery_days"] is not None]
print(f"A6 에너지 {len(en)}개 자산,"
      f" -30%보다 깊은 낙폭 {len(eps)}번")
print("  바닥까지 중앙",
      med([e["to_trough_days"] for e in eps]))
print("  고점→회복 중앙",
      med([e["to_trough_days"] + e["recovery_days"]
           for e in ok]))
print("  바닥→회복 중앙",
      med([e["recovery_days"] for e in ok]))
print("  미회복", sum(e["recovered"] is None for e in eps))
e = next(e for e in ok if e["peak"] == "2020-01-06"
         and e["depth"] < -0.8)
p, t = (date.fromisoformat(e[k]) for k in ("peak", "trough"))
print(f"  {e['peak']}→{e['trough']} {e['depth']:.1%}"
      f" 달력 {(t - p).days}일 기록 {e['to_trough_days']}일")

CY = load_js("data_bundle.js", "window.RD")["cuts"]
at = lambda pts, o: next(q[1] for q in pts if q[0] == o)
upper = lambda v: sorted(v)[len(v) >> 1]  # analog.html:25
rec = [c for c in CY if c["rec"]]
nor = [c for c in CY if not c["rec"]]
print("A7 첫 인하", len(CY), "번, 침체 동반",
      [c["date"][:4] for c in rec])
print("  섞은 값 p=   0%    25%    50%   100%")
for o in (60, 125, 250):
    r = upper([at(c["spx"], o) for c in rec])
    n = upper([at(c["spx"], o) for c in nor])
    m = [p * r + (1 - p) * n - 100 for p in (0, .25, .5, 1)]
    print(f"  +{o:3d}일 " + " ".join(f"{x:+6.1f}" for x in m))
v = sorted(at(c["spx"], 250) - 100 for c in nor)
print("  침체 없음 +250:", [round(x, 1) for x in v])
print(f"  화면 {upper(v):+.1f} / 중앙값 {median(v):+.1f}")
dn = [c["date"][:4] for c in CY if at(c["y10"], 250) < 0]
print("  +250일 10년물이 내린 주기:", dn)
