# ch24_score_browse.py - H1 채점 결과 훑어보기(scorebrowse.html)의 stats()를 파이썬으로 옮겨
# 사이트가 싣는 채점 묶음(score_data.js)으로 화면의 판정·비교 표를 다시 구한다.
# 읽는 파일: site2/analysis_src/research/assets/score_data.js(SC), ledger_data.js(LG)
#            case_worker/range_engine.py 의 block_ci(ast 로 그 함수만 꺼내 실행)
import ast, math, os, sys, json
from pathlib import Path
from statistics import NormalDist
import numpy as np

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없습니다. 사이트 소스가 없으면 ch24/out/ 의 출력 파일을 읽으면 된다."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"]); A = ROOT / "site2/analysis_src/research/assets"

def load_js(name):                            # "window.XX={...};" -> dict
    t = (A / name).read_text(encoding="utf8")
    return json.loads(t[t.index("=") + 1:].rstrip().rstrip(";"))

SC, LG = load_js("score_data.js"), load_js("ledger_data.js")
Z = 1.2815516                                 # 화면과 같은 값: 표준정규 90% 분위수

def stats(rows):                              # scorebrowse.html 의 stats() 와 같은 식
    n = len(rows); inn = sum(.1 < p < .9 for *_, p in rows) / n
    lo = sum(p <= .1 for *_, p in rows) / n; hi = sum(p >= .9 for *_, p in rows) / n
    br = sum((pu - (r > 0)) ** 2 for mu, sd, pu, r, p in rows) / n
    base = sum(r > 0 for mu, sd, pu, r, p in rows) / n
    brc = sum((base - (r > 0)) ** 2 for mu, sd, pu, r, p in rows) / n
    w = sum(2 * Z * sd for mu, sd, pu, r, p in rows) / n
    return dict(n=n, inn=inn, lo=lo, hi=hi, br=br, brc=brc, w=w)

pct = lambda x: f"{x * 100:.0f}%"
print(f"예측 지평 H = {SC['H']}거래일, 자산 {list(SC['a'])}")
for a, D in SC["a"].items():
    for m, rows in D["m"].items():
        s = stats(rows); unit = D["unit"]
        wtxt = f"{s['w'] * 100:.0f}bp" if unit == "pp" else f"{(math.exp(s['w']) - 1) * 100:.1f}%"
        brtxt = "-" if m == "vol63" else f"{s['br']:.3f}(기준 {s['brc']:.3f})"
        k = round(s["inn"] * s["n"])
        print(f"  {a:5} {m:5} 적중 {k}/{s['n']}={s['inn'] * 100:.1f}%(화면 {pct(s['inn'])})"
              f" 아래/위 {pct(s['lo'])}/{pct(s['hi'])} 폭 {wtxt} 브라이어 {brtxt}")

# 같은 판정을 '범위 양 끝과 실제값'으로 다시 센다(pit 가 정규분포 누적확률인지 확인)
rows = SC["a"]["spx"]["m"]["vol63"]
band = [mu - Z * sd <= r <= mu + Z * sd for mu, sd, pu, r, p in rows]
pitc = [abs(NormalDist(mu, sd).cdf(r) - p) for mu, sd, pu, r, p in rows]
print(f"\nS&P 500 · vol63: 범위 안 {sum(band)}/{len(band)} = {sum(band) / len(band) * 100:.1f}%,"
      f" pit 와 정규 누적확률 차이 최대 {max(pitc):.4f}")

# range_engine.py 의 block_ci 를 그대로 꺼내 이 적중 열에 씌운다
src = (ROOT / "case_worker/range_engine.py").read_text(encoding="utf8")
fn = next(n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == "block_ci")
ns = {"np": np, "math": math}; exec(compile(ast.Module([fn], []), "block_ci", "exec"), ns)
hit = [.1 < p < .9 for *_, p in rows]
print(f"block_ci(3점 블록, 300회, 씨앗 7): {ns['block_ci'](hit)}")
print(f"block_ci(블록 1 = 보통 부트스트랩): {ns['block_ci'](hit, blk=1)}")
print(f"block_ci(블록 12 = 1년 묶음): {ns['block_ci'](hit, blk=12)}")

# 사전 등록 표와 예측 장부
pre = SC["pre"]; by = {}
for p in pre: by[p["site"]] = by.get(p["site"], 0) + 1
st = {p["status"] for p in pre}
print(f"\n사전 등록 {len(pre)}건 {by}, 상태 {st}, 표본 외 일수 최대 {max(p['oos'] for p in pre)}")
print(f"예측 장부 기준일 {LG['asof']}, 봉인 기록 {len(LG['records'])}건, 메모 '{LG['note']}'")

# 예측 장부 화면의 '예시' 봉인 해시를 같은 문자열로 다시 만든다(ledger.html 56줄의 body)
import hashlib
body = json.dumps({"id": "EXAMPLE", "q": "다음 회의 9번(약 12개월) 안에 첫 금리 인하가 있는가",
                   "p": 0.14, "prev": "genesis", "world": "v2"}, ensure_ascii=False, separators=(",", ":"))
print(f"봉인 본문 {body}")
print(f"SHA-256 {hashlib.sha256(body.encode('utf8')).hexdigest()}")
print(f"확률만 0.15 로 바꾸면 {hashlib.sha256(body.replace('0.14', '0.15').encode('utf8')).hexdigest()}")
