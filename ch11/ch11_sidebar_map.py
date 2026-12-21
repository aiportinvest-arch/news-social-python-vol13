# 분석 시뮬레이션 사이드바가 몇 개 화면으로 끝나는지
# 빌드 확장 파일을 차례로 적용해 다시 센다(실행 없이 값만).
# ext10.py 처음 목록 → ext16.py 머리 글자 당김 → ext20.py
import os, sys, ast
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch11/out/ 의"
          " 출력 파일을 읽으면 된다.")
    sys.exit(2)
S2 = Path(os.environ["AIPORT_ROOT"]) / "site2"

def literal(fname, var):   # 대입문의 오른쪽 값만 꺼낸다
    tree = ast.parse((S2 / fname).read_text(encoding="utf8"))
    for nd in tree.body:
        if isinstance(nd, ast.Assign) and \
                any(getattr(t, "id", "") == var
                    for t in nd.targets):
            return ast.literal_eval(nd.value)

SB = literal("ext10.py", "SBCATS")
REC = literal("ext10.py", "REC")
PRE = literal("ext15.py", "PRE")
print("ext10 처음:", {c[0]: len(c[4]) for c in SB},
      "합계", sum(len(c[4]) for c in SB))
M = dict(zip("BCDEFGHI", "ABCDEFGH"))     # ext16.py:66
mid = lambda i: M.get(i[0], i[0]) + i[1:]
SB = [(M[c[0]], [mid(a) for a, *_ in c[4]]) for c in SB]
REC = {k: [mid(i) for i in v] for k, v in REC.items()}
SB = [(g, ids + (["B9", "B12", "B13"] if g == "B" else []))
      for g, ids in SB]                   # ext20.py:12-14
SB = [(g, [i for i in ids if i != "D4"])
      for g, ids in SB]                   # ext20.py:18-19
for g, ids in SB:
    n = sorted(int(i[1:]) for i in ids)
    gap = [f"{g}{k}" for k in range(1, n[-1]) if k not in n]
    print(f"  {g} {len(ids):2d}개 빈 번호 {gap or '-'}")
print("합계", sum(len(ids) for _, ids in SB))
for k in ("금리·통화정책", "증시·기업"):
    print(f"관련 화면 {k}: {REC[k]}")
print("이슈 번호 → A1 사건 종류 / 볼 자산 / 거래일 / A3 기준값")
for i, (k, (types, kr, us, win)) in enumerate(PRE.items()):
    x = 25 if kr == "L:tnx" else 5
    print(f"  {i:2d} {k:8s} {len(types)}종 {kr[2:]:6s}"
          f" {win:2d} {x}")
