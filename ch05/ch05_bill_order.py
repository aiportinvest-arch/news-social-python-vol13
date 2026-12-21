# 5장: 국회 카드 '시장 관련성 높은 순'(ext5.py:85-87 의 _rel_score)을 실제 입법예고 목록에 돌려 본다.
# 법안 이름에 든 낱말 21개마다 2점. 같은 점수끼리는 원래 목록 순서(파이썬 sorted 는 안정 정렬)를 지킨다.
import os, sys, ast, json
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch05/out/ 의 출력 파일을 읽으면 된다."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])

tree = ast.parse((ROOT / "site2" / "ext5.py").read_text(encoding="utf8"))
fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "_rel_score")
ns = {}; exec(compile(ast.Module(body=[fn], type_ignores=[]), "ext5.py", "exec"), ns); score = ns["_rel_score"]

A = json.load(open(ROOT / "data" / "assembly_noti.json", encoding="utf8"))["items"]
ends = sorted({b["end"] for b in A})
print(f"입법예고 {len(A)}건, 의견 마감일 {len(ends)}개 ({ends[0]} ~ {ends[-1]})")
zero = sum(1 for b in A if score(b["name"]) == 0)
print(f"점수 0점(낱말이 하나도 안 걸림): {zero}건 = {zero / len(A) * 100:.0f}%")

def show(day, k=4):
    bills = sorted([b for b in A if b["end"] == day], key=lambda b: -score(b["name"]))
    print(f"\n{day} 마감 {len(bills)}건 · 화면 상위 {min(k, len(bills))}건 · 나머지 {max(0, len(bills) - k)}건")
    for i, b in enumerate(bills[:k], 1):
        print(f"  {i}. [{score(b['name'])}점] {b['name']} · {b['committee']}")
    dist = {}
    for b in bills: dist[score(b["name"])] = dist.get(score(b["name"]), 0) + 1
    print("  점수 분포:", ", ".join(f"{s}점 {c}건" for s, c in sorted(dist.items(), reverse=True)))
    return bills

b1 = show("2026-11-20")
for i, b in enumerate(b1, 1):
    if b["name"].startswith("주택법"):
        print(f"  '주택법' 법안은 {i}번째, {score(b['name'])}점 → 펼쳐야 보인다")
show("2026-11-21")

# 같은 점수에서 순서를 가르는 것은 무엇인가: '지원 특별법안'이 '국민연금법'보다 앞선 이유
w = ["금융", "세", "은행", "보험", "증권", "자본시장", "부동산", "주택", "연금", "가상자산", "조세", "공정거래", "상법", "대출", "임대", "전세", "예금", "채권", "투자", "소득", "법인"]
for name in ("2029 대전 세계상이군인체육대회 지원 특별법안", "국민연금법 일부개정법률안", "주택법 일부개정법률안", "조세특례제한법 일부개정법률안"):
    print(f"  {name}: 걸린 낱말 {[k for k in w if k in name]} → {score(name)}점")
