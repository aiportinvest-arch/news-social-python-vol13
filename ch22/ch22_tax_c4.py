# ch22_tax_c4.py — 세금·비용 계산기(C4)의 취득세 함수를 node 로 직접 불러, '조정대상지역' 칸 하나가 만드는 차이를 잰다.
# 읽는 파일: site2/analysis_src/property/assets/engine/{tax_kr.js, rules.js, rules_kr.json}
# 소스 폴더에는 아무것도 쓰지 않는다(node 코드는 표준 입력으로 넘긴다).
import os, sys, json, shutil, subprocess
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch22/out/ch22_tax_c4.txt 를 읽으면 된다.")
    sys.exit(2)
if not shutil.which("node"):
    print("node 가 없다. ch22/out/ch22_tax_c4.txt 를 읽으면 된다.")
    sys.exit(2)
ENG = Path(os.environ["AIPORT_ROOT"]) / "site2" / "analysis_src" / "property" / "assets" / "engine"
raw = json.loads((ENG / "rules_kr.json").read_text(encoding="utf-8"))
print("규칙표 기준:", raw["asof"])

CASES = [  # (설명, 입력) — 금액은 원
    ("9억·2주택·조정 O", dict(price=9e8, areaM2=84, houses=2, adjusted=True, temporary2=False)),
    ("9억·2주택·조정 X", dict(price=9e8, areaM2=84, houses=2, adjusted=False, temporary2=False)),
    ("9억·2주택·조정 O·일시적 2주택", dict(price=9e8, areaM2=84, houses=2, adjusted=True, temporary2=True)),
    ("9억·3주택·조정 X", dict(price=9e8, areaM2=84, houses=3, adjusted=False, temporary2=False)),
]
js = """
import { pathToFileURL } from "node:url";
import { readFileSync } from "node:fs";
const [eng, arg] = process.argv.slice(-2), cases = JSON.parse(arg);
const T = await import(pathToFileURL(eng + "/tax_kr.js").href);
const L = await import(pathToFileURL(eng + "/rules.js").href);
const R = L.loadRules(JSON.parse(readFileSync(eng + "/rules_kr.json", "utf8")));
console.log(JSON.stringify(cases.map(h => T.acquisitionTax(h, R))));
"""
out = subprocess.run(["node", "--input-type=module", "-", str(ENG), json.dumps([c[1] for c in CASES])],
                     input=js, capture_output=True, text=True, encoding="utf-8")
if out.returncode:
    print(out.stderr)
    sys.exit(1)
res = json.loads(out.stdout)
man = lambda x: f"{round(x / 1e4):,}만원"
print("\n취득세 계산(전용 84㎡라 농어촌특별세 없음)")
print(f"  {'경우':28} {'세율':>6} {'취득세':>11} {'지방교육세':>9} {'합계':>11} 중과")
for (name, _), r in zip(CASES, res):
    print(f"  {name:28} {r['ratePct']:5.2f}% {man(r['tax']):>11} {man(r['edu']):>9} {man(r['total']):>11} {'예' if r['surcharge'] else '아니오'}")
a, b = res[0], res[1]
print(f"\n조정대상지역 칸 하나의 차이(2주택): 취득세 {man(a['tax'] - b['tax'])}, 합계 {man(a['total'] - b['total'])}")
print(f"합계 비율: {a['total'] / b['total']:.2f}배")
