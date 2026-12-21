# ch17_listed_dd.py - 종목 낙폭(G3) 표를 다시 만든다: 사모주식 탭의 상장 운용사 14곳 분기말 주가 지수
# (2022Q1 = 100)로 최대 낙폭·현재 낙폭·최악 분기를 계산하고(pages.js bdcStats 와 같은 식),
# 이름은 캡처 모드(capmask.js)와 같은 규칙으로 '상장 운용사 A…'로 바꿔 찍는다. 종목 코드는 찍지 않는다.
# 읽는 자료: AIPORT_ROOT/site2/analysis_src/private/data/market.json, series.json
import os, sys, json
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없습니다. 사이트 소스가 없으면 ch17/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
DATA = Path(os.environ["AIPORT_ROOT"]) / "site2/analysis_src/private/data"
M = json.loads((DATA / "market.json").read_text(encoding="utf-8"))
SR = json.loads((DATA / "series.json").read_text(encoding="utf-8"))
U, Q = M["uni"], SR["quarters_fin"]

def fnv(s):                      # capmask.js hash(): FNV-1a 32비트
    h = 2166136261
    for c in s: h ^= ord(c); h = (h * 16777619) & 0xFFFFFFFF
    return h

def letter(i):                   # capmask.js letter(): 0 -> A, 25 -> Z, 26 -> AA
    s, i = "", i + 1
    while i > 0: r = (i - 1) % 26; s = chr(65 + r) + s; i = (i - 1) // 26
    return s

tt = {}                          # 종목 -> 유형(먼저 정해진 것 우선), capmask.js 의 setT 순서
for tk in list(SR["bdc"]) + U["credit"]["tk"]: tt.setdefault(tk, "bdc")
for tk in U["pe"]["tk"] + list(SR["mgr"]): tt.setdefault(tk, "mgr")
for s in ("real", "vc", "hf", "sec"): [tt.setdefault(tk, s) for tk in U[s]["tk"]]
mgr = sorted([tk for tk, ty in tt.items() if ty == "mgr"], key=lambda tk: fnv("t:" + tk))
LABEL, li = {}, 0
for tk in mgr:
    while True:
        lt = letter(li); li += 1
        if lt not in tt: break
    LABEL[tk] = "상장 운용사 " + lt

rows = []
for tk in U["pe"]["tk"]:
    nav = M["qidx"][tk]; idx = [i for i, v in enumerate(nav) if v is not None]
    if len(idx) < 8: continue
    navs = [nav[i] for i in idx]; pk = -1e18; dd = []
    for v in navs: pk = max(pk, v); dd.append(v / pk - 1)
    ch = [(navs[k] / navs[k - 1] - 1, Q[idx[k]]) for k in range(1, len(idx)) if idx[k] == idx[k - 1] + 1]
    w = min(ch)
    rows.append(dict(lab=LABEL[tk], last=navs[-1], mdd=min(dd), cur=dd[-1], worst=w[0], wq=w[1], n=len(idx),
                     q3=dict((q, r) for r, q in ch).get("2022Q3"), q4=dict((q, r) for r, q in ch).get("2022Q4")))
rows.sort(key=lambda r: r["lab"])
print("이름              최근 지수  최대 낙폭  현재 낙폭  최악 분기(언제)    건수")
for r in rows:
    print(f"{r['lab']:<12}  {r['last']:7.0f}  {r['mdd']*100:+7.1f}%  {r['cur']*100:+7.1f}%  {r['worst']*100:+6.1f}%({r['wq']})  {r['n']:>3}")

def med(a):
    b = sorted(a); n = len(b); return b[n // 2] if n % 2 else (b[n // 2 - 1] + b[n // 2]) / 2
print(f"\n{len(rows)}곳 · 최근 지수 {min(r['last'] for r in rows):.0f}~{max(r['last'] for r in rows):.0f}"
      f" · 최대 낙폭 중앙 {med([r['mdd'] for r in rows])*100:.1f}% · 최악 분기 중앙 {med([r['worst'] for r in rows])*100:.1f}%")
from collections import Counter
print("최악 분기가 몰린 곳:", dict(Counter(r["wq"] for r in rows).most_common(4)))
both = [r for r in rows if r["q3"] is not None and r["q4"] is not None]
print(f"2022Q3·Q4 변화가 모두 있는 {len(both)}곳: Q3 중앙 {med([r['q3'] for r in both])*100:+.1f}%,"
      f" Q4 중앙 {med([r['q4'] for r in both])*100:+.1f}%, Q4에 오른 곳 {sum(r['q4'] > 0 for r in both)}곳")
