# 이슈 → 분석 화면 미리 채움 표(ext15.py PRE)와 사건 종류 확장(A4_TYPES)을 ast 로 읽어 펼친다
import os, sys, ast, json
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없습니다. 사이트 소스가 없으면 ch09/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
tree = ast.parse((ROOT / "site2" / "ext15.py").read_text(encoding="utf8"))


def lit(name):
    for n in tree.body:
        if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in n.targets):
            return n.lineno, n.end_lineno, ast.literal_eval(n.value)
    raise KeyError(name)


a, b, PRE = lit("PRE")
print(f"PRE 줄 {a}~{b}: 주제 {len(PRE)}개 (주소 ?i= 는 이 순서의 번호)")
print(f"{'i':>2s} {'주제':10s} {'사건 종류':28s} {'국내판':9s} {'영문판':9s} 창")
for i, (topic, (types, kr, us, win)) in enumerate(PRE.items()):
    print(f"{i:2d} {topic:10s} {'+'.join(types):28s} {kr:9s} {us:9s} {win}")

a, b, PREFILLED = lit("PREFILLED")
print(f"\nPREFILLED 줄 {a}: {sorted('/'.join(x) for x in PREFILLED)}")

a, b, A4 = lit("A4_TYPES")
EL = {e["id"]: e for e in json.loads((ROOT / "out" / "event_library.json").read_text(encoding="utf8"))["events"]}
print(f"\nA4_TYPES 줄 {a}~{b}: 사건 박물관 사건을 새 종류로 묶음")
for k, (names, ids) in A4.items():
    ok = [i for i in ids if i in EL and EL[i]["review"] == "ok"]
    print(f"  {k:10s} {names[0]:14s} {len(ok)}건 {', '.join(i + ' ' + EL[i]['date'] for i in ok)}")

used = sorted({t for v in PRE.values() for t in v[0]})
print("\nPRE 가 쓰는 사건 종류", len(used), "개:", ", ".join(used))
print("PRE 가 한 번도 넘기지 않는 A4 종류:", [k for k in A4 if k not in used])
wins = {}
for v in PRE.values():
    wins[v[3]] = wins.get(v[3], 0) + 1
print("창 분포", wins)
