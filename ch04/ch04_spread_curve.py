# 4장: 확산 릴 장면 2의 두 시간 값(SPAN_H·KR_LAG)과 누적 매체 수를 수집 제목에서 다시 구한다.
# build.py 의 _pat·SRC·_outlet 을 ast 로 뽑아 그대로 쓰고(빌드 전체는 돌리지 않음),
# 분석 배치가 남긴 analysis_diffusion_fomc_minutes.json(같은 출처·같은 제목 단위)과 견준다.
import os, sys, ast, re, json, datetime as dt
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch04/out/ 의 출력 파일을 읽으면 된다."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])

# 1) build.py 에서 필요한 세 조각만 꺼낸다
src = (ROOT / "site2" / "build.py").read_text(encoding="utf8")
want = {"_pat", "SRC", "_outlet"}; body = []
for node in ast.parse(src).body:
    names = {t.id for t in getattr(node, "targets", []) if isinstance(t, ast.Name)} | ({node.name} if isinstance(node, ast.FunctionDef) else set())
    if names & want: body.append(node)
ns = {"re": re}; exec(compile(ast.Module(body=body, type_ignores=[]), "build.py", "exec"), ns)
_pat, _outlet = ns["_pat"], ns["_outlet"]

# 2) build.py:211-224 와 같은 순서로 매체 단위 첫 보도를 모은다
items = [json.loads(l) for l in open(ROOT / "data" / "items.jsonl", encoding="utf8")]
cl = sorted([x for x in items if x.get("ts") and x["ts"] >= "2026-11-17" and _pat.search(x["title"])], key=lambda x: x["ts"])
PTS, seen = [], set()
for x in cl:
    o = _outlet(x)
    if o in seen: continue
    seen.add(o); PTS.append({"ts": x["ts"], "kr": x["region"] == "KR"})
f = dt.datetime.fromisoformat
REL = f("2026-11-18T19:00:00+00:00"); T0, T1 = f(PTS[0]["ts"]), f(PTS[-1]["ts"])
KRF = next(p for p in PTS if p["kr"])
span = (T1 - T0).total_seconds() / 3600; lag = (f(KRF["ts"]) - REL).total_seconds() / 3600
print(f"패턴에 걸린 제목 {len(cl)}건 → 매체 단위 {len(PTS)}곳 (국내 {sum(p['kr'] for p in PTS)}곳)")
print(f"SPAN_H  첫 점 {T0:%m-%d %H:%M} → 끝 점 {T1:%m-%d %H:%M} = {span:.4f}시간 → round {round(span, 1)}")
print(f"KR_LAG  공개 {REL:%H:%M} → 국내 첫 {f(KRF['ts']):%H:%M:%S} = {lag:.4f}시간 → round {round(lag, 1)}")

# 3) 공개 시각 기준으로 몇 곳이 언제 붙었나
rel_h = [(f(p["ts"]) - REL).total_seconds() / 3600 for p in PTS]
print(f"공개 전 {sum(h < 0 for h in rel_h)}곳 (첫 점은 공개 {-rel_h[0]:.1f}시간 전)")
for cut in (0.5, 1, 2, 3, 6):
    print(f"  공개 뒤 {cut:>3}시간 안: 누적 {sum(h <= cut for h in rel_h):>2}곳")
half = len(PTS) / 2; k = next(i for i, _ in enumerate(rel_h) if i + 1 >= half)
print(f"누적이 절반({half:g}곳)에 닿은 시각: 공개 {rel_h[k]:+.2f}시간")
kr_h = [round(h, 2) for h, p in zip(rel_h, PTS) if p["kr"]]
print("국내 점(공개 기준 시간):", kr_h)
print(f"국내 첫 점 직전까지 해외 {sum(1 for h, p in zip(rel_h, PTS) if not p['kr'] and h < kr_h[0])}곳")

# 4) 분석 배치(build_analysis.py)의 묶음: (원천, 제목 앞 30자) 단위
D = json.load(open(ROOT / "out" / "analysis_diffusion_fomc_minutes.json", encoding="utf8"))
dk = sum(1 for c in D["items"] if c["region"] == "KR")
print(f"분석 JSON  n={D['n']} (국내 {dk}) · 첫 해외 {D['first_overseas'][5:16]} · 첫 국내 {D['first_korea'][5:16]} · kr_lag_hours={D['kr_lag_hours']}")
print("  → 이 kr_lag 는 '첫 해외 보도 → 첫 국내 보도', 화면의 KR_LAG 는 '공식 공개 → 첫 국내 보도'")
print(f"화면 값 대조: 매체 28 / {len(PTS)}, 26.4시간 / {round(span, 1)}, 2.8시간 / {round(lag, 1)}")
