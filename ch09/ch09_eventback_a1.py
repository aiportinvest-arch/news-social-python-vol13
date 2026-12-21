# A1 과거 사건 되짚기 다시 계산: market_data.js(MK) + watch.js 의 W.at·W.evRet 를 파이썬으로 옮긴다
import os, sys, json, bisect
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없습니다. 사이트 소스가 없으면 ch09/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
A = ROOT / "site2" / "analysis_src" / "research" / "assets"
txt = (A / "market_data.js").read_text(encoding="utf8")
MK = json.loads(txt[txt.index("=") + 1:].rstrip().rstrip(";"))      # window.MK={...};
D = MK["long"]["dates"]
KIND = {"tnx": "yld", "vix": "lvl"}                                  # W.LEVEL, 나머지는 지수(idx)
print("MK 기준일", MK["asof"], "· 긴 자료", D[0], "~", D[-1], len(D), "거래일 ·", ", ".join(MK["long"]["s"]))


def at(d):                       # W.at: d 이상인 첫 거래일 자리(이분 탐색)
    if d > D[-1] or d < D[0]:
        return -1
    return bisect.bisect_left(D, d)


def ev_ret(key, d, win):         # W.evRet: 사건 전날 종가 → 사건일을 1일째로 센 win 번째 날
    v, i = MK["long"]["s"][key], at(d)
    if i < 1 or i + win - 1 >= len(v):
        return None
    a, b = v[i - 1], v[i + win - 1]
    if a is None or b is None:
        return None
    k = KIND.get(key, "idx")
    return (b / a - 1) * 100 if k == "idx" else (b - a) * 100 if k == "yld" else b - a


def med(xs):
    b = sorted(x for x in xs if x is not None)
    n = len(b)
    return None if not n else b[n // 2] if n % 2 else (b[n // 2 - 1] + b[n // 2]) / 2


def summary(types, win, keys=("tnx", "spx", "kospi", "usdkrw"), rows=True):
    evs = sorted((e for e in MK["ev"] if e[1] in types), key=lambda e: e[0], reverse=True)
    print(f"\n[{'+'.join(types)}] {len(evs)}건 · {win}거래일 · 열 " + " ".join(keys))
    for e in evs if rows else []:
        cells = [ev_ret(k, e[0], win) for k in keys]
        print(f"  {e[0]} {e[1]:8s}", " ".join("     —" if c is None else f"{c:+6.1f}" for c in cells))
    for k in keys:
        v = [x for x in (ev_ret(k, e[0], win) for e in evs) if x is not None]
        unit = "bp" if KIND.get(k) == "yld" else "%"
        print(f"  {k:6s} n={len(v)} 중앙 {med(v):+.1f}{unit} · 오른 {sum(x > 0 for x in v) / len(v):.0%} · 최저 {min(v):+.1f} · 최고 {max(v):+.1f}")


summary(["fedcut", "fedhike"], 20, rows=False)   # ?i=0 금리·통화정책 미리 채움
summary(["fedhike"], 20)                # 화면에서 '연준 첫 인하' 칩을 끈 상태

# 같은 '+20' 이라도 화면마다 세는 법이 다르다: A1 은 사건일=1일째, 사건 박물관은 사건일=t0
EL = {e["id"]: e for e in json.loads((ROOT / "out" / "event_library.json").read_text(encoding="utf8"))["events"]}
s = MK["long"]["s"]["spx"]
for eid in ("E01", "E04"):
    e = EL[eid]
    i = at(e["date"])
    a1 = ev_ret("spx", e["date"], 20)
    mu = (s[i + 20] / s[i - 1] - 1) * 100
    print(f"\n{eid} {e['date']} S&P500  A1 20거래일({D[i + 19]}) {a1:+.2f}%")
    print(f"    박물관 t+20({D[i + 20]}) {mu:+.2f}% · 저장값 {e['spx'][30]:+.2f}%")
