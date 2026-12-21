# A2 사건 반응 지도(시장 지수만, 20거래일) 다시 계산: 칸 중앙값·n·흐린 칸·처음 고르는 칸
import os, sys, ast, json, bisect
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없습니다. 사이트 소스가 없으면 ch09/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
txt = (ROOT / "site2" / "analysis_src" / "research" / "assets" / "market_data.js").read_text(encoding="utf8")
MK = json.loads(txt[txt.index("=") + 1:].rstrip().rstrip(";"))
D, S = MK["long"]["dates"], MK["long"]["s"]
KIND = {"tnx": "yld", "vix": "lvl"}

# ns_events.js 는 빌드 때 만들어진다: ext15.py 의 A4_TYPES + 사건 라이브러리(검수됨)로 같은 목록을 만든다
tree = ast.parse((ROOT / "site2" / "ext15.py").read_text(encoding="utf8"))
A4 = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "A4_TYPES")
EL = {e["id"]: e for e in json.loads((ROOT / "out" / "event_library.json").read_text(encoding="utf8"))["events"]}
ns_ev = [[EL[i]["date"], k, EL[i]["ko"]] for k, (nm, ids) in A4.items() for i in ids if i in EL and EL[i]["review"] == "ok"]
names = {k: v["ko"] for k, v in MK["evt"].items()} | {k: nm[0] for k, (nm, ids) in A4.items()}
EVS = [e[:3] for e in MK["ev"]] + sorted(ns_ev)       # 한국어 화면은 kr 종류까지 모두 보인다
TY = list(dict.fromkeys(e[1] for e in EVS))
COLS = ["spx", "kospi", "tnx", "usdkrw", "copper", "vix"]                       # '시장 지수만'(국내판)


def ev_ret(k, d, win):
    v = S[k]
    if d > D[-1] or d < D[0]:
        return None
    i = bisect.bisect_left(D, d)
    if i < 1 or i + win - 1 >= len(v) or v[i - 1] is None or v[i + win - 1] is None:
        return None
    a, b = v[i - 1], v[i + win - 1]
    return (b / a - 1) * 100 if KIND.get(k, "idx") == "idx" else (b - a) * 100 if KIND[k] == "yld" else b - a


def med(b):
    b = sorted(b)
    n = len(b)
    return None if not n else b[n // 2] if n % 2 else (b[n // 2 - 1] + b[n // 2]) / 2


win = 20
M = {}
print(f"{'종류':9s}  건 " + "".join(f"{c:>7s}" for c in COLS) + "   (* = 3건 미만)")
for t in TY:
    row = []
    for k in COLS:
        v = [x for x in (ev_ret(k, e[0], win) for e in EVS if e[1] == t) if x is not None]
        M[t, k] = (med(v), len(v))
        row.append("      —" if not v else f"{med(v):+6.1f}{'*' if len(v) < 3 else ' '}")
    print(f"{t:10s} {sum(e[1] == t for e in EVS):2d} " + "".join(row))

cells = [(t, k) for t in TY for k in COLS if M[t, k][1]]
thin = [c for c in cells if M[c][1] < 3]
print(f"\n값 있는 칸 {len(cells)} · 3건 미만(흐린 칸) {len(thin)} · 빈 칸 {len(TY) * len(COLS) - len(cells)}")
print("종류 수", len(TY), "· 사건 1건뿐인 종류", sum(sum(e[1] == t for e in EVS) == 1 for t in TY))

# reactmap.html: n>=3 칸 가운데 |중앙값| 이 가장 큰 칸을 먼저 고른다 — 단위(bp·%·pt)를 가리지 않는다
best = max((c for c in cells if M[c][1] >= 3), key=lambda c: abs(M[c][0]))
print("처음 고르는 칸:", names[best[0]], "×", best[1], f"{M[best][0]:+.1f}", "n=" + str(M[best][1]))
best_pct = max((c for c in cells if M[c][1] >= 3 and KIND.get(c[1], "idx") == "idx"), key=lambda c: abs(M[c][0]))
print("% 칸만 보면:", names[best_pct[0]], "×", best_pct[1], f"{M[best_pct][0]:+.1f}%", "n=" + str(M[best_pct][1]))
pol = [e for e in EVS if e[1] == "policy"]
print("선거·정책(policy) 사건 날짜:", [e[0] for e in pol], "· 자료 끝", D[-1])
