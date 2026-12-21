# '검수됨' 43건이 어느 줄에서 검수됨이 되었는지 나눠 센다(event_library.py 를 실행하지 않고 ast 로 읽는다)
import os, sys, ast, json
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없습니다. 사이트 소스가 없으면 ch07/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
src = (ROOT / "analysis_data" / "event_library.py").read_text(encoding="utf8")
tree = ast.parse(src)


def assigned(name):
    for n in tree.body:
        if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in n.targets):
            return n
    raise KeyError(name)


new_node, ver_node, evt_node = assigned("NEW"), assigned("VERIFIED"), assigned("EVT")
NEW_IDS = [elt.elts[0].value for elt in new_node.value.elts]          # 튜플 첫 칸 = 사건 아이디
VER_IDS = [k.value for k in ver_node.value.keys]                       # 값(원문 주소)은 읽지 않는다
E_IDS = [k.value for k in evt_node.value.keys]
print("NEW 줄", new_node.lineno, "~", new_node.end_lineno, ":", len(NEW_IDS), "건")
print("EVT 줄", evt_node.lineno, ":", len(E_IDS), "건(E01~E15, 생성 줄 93에서 'ok')")
print("VERIFIED 줄", ver_node.lineno, "~", ver_node.end_lineno, ":", len(VER_IDS), "건 →", ", ".join(VER_IDS))

D = json.loads((ROOT / "out" / "event_library.json").read_text(encoding="utf8"))
by = {e["id"]: e for e in D["events"]}
rule = [i for i in NEW_IDS if i not in VER_IDS]
with_evid = [i for i in rule if by[i].get("evid")]
print("\n규칙 줄(143: 근거 줄이 붙으면 ok)로 검수됨이 된 사건", len(with_evid), "/", len(rule))
print("  ", ", ".join(with_evid))
kinds = {}
for i in with_evid:
    kinds[by[i]["src"]] = kinds.get(by[i]["src"], 0) + 1
print("  근거 문구별:", kinds)

stage = {"E(공개 기록 문서 종류·날짜)": len(E_IDS), "VERIFIED(1차 문서 대조)": len(VER_IDS), "근거 줄 규칙": len(with_evid)}
print("\n나눠 센 합", stage, "=", sum(stage.values()), "· JSON reviewed =", D["reviewed"])

# 근거 문구가 '공개 보도' 한 마디뿐인 사건
thin = [i for i, e in by.items() if e["src"].strip() in ("공개 보도", "Public reports")]
print("근거가 '공개 보도' 뿐인 사건", len(thin), "건:", ", ".join(sorted(thin)))

# 근거 줄에 덧붙은 문턱 줄(정책금리 0.2%p, 비트코인 6%)이 실제로 붙은 사건
pol = [x["id"] for x in D["events"] if "정책금리" in x.get("evid", "")]
btc = [x["id"] for x in D["events"] if "비트코인" in x.get("evid", "")]
rates = [x["id"] for x in D["events"] if x["type"] == "rates"]
print("\n정책금리 줄:", len(pol), "/ 금리 유형", len(rates), "→ 빠진 사건", [i for i in rates if i not in pol])
print("비트코인 줄:", len(btc), "/ 가상자산 유형", sum(1 for x in D["events"] if x["type"] == "crypto"), "→", btc)
