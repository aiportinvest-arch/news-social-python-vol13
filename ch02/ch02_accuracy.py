# ch02_accuracy.py - 화면의 두 정확도(태깅 93.9%, 분위기 0.777)를 저장된 점검 기록에서 다시 구한다
# 읽는 자료: AIPORT_ROOT/out/sentiment_accuracy.json, tag_accuracy.json, tag_sample.json,
#            AIPORT_ROOT/data/tag_labels.json, collectors/news_derive.py·sentiment_eval.py(함수만 뽑음)
import ast
import json
import os
import re
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch02/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])


def pick(path, keep):  # 파일에서 필요한 정의만 골라 실행(파일 전체를 실행하지 않는다)
    body = [n for n in ast.parse(path.read_text(encoding="utf8")).body
            if (isinstance(n, ast.FunctionDef) and n.name in keep)
            or (isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") in keep)]
    ns = {"re": re}
    exec(compile(ast.Module(body=body, type_ignores=[]), path.name, "exec"), ns)
    return ns


def load(*p):
    return json.loads(ROOT.joinpath(*p).read_text(encoding="utf8"))


ev = pick(ROOT / "collectors" / "sentiment_eval.py", {"metrics"})
nd = pick(ROOT / "collectors" / "news_derive.py", {"TOPICS", "WEAK", "ENT", "_RX", "_rx", "_NOPRE", "_hit", "tag"})

# 1) 분위기: 저장값(정밀도·재현율·건수)에서 맞힌 건수를 되살린다
acc = load("out", "sentiment_accuracy.json")["claude300"]
n = acc["n"]
tp = {c: round(acc[c]["precision"] * acc[c]["pred"]) for c in ("neg", "pos")}
hit = round(acc["accuracy"] * n)
print("[분위기] 참조 라벨", n, "건, 일치", hit, "건 =", acc["accuracy"])
for c, nm in (("neg", "부정"), ("pos", "긍정")):
    a = acc[c]
    print(f"  {nm}: 규칙이 {nm}이라 한 {a['pred']}건 중 {tp[c]}건 맞음(정밀도 {a['precision']}),"
          f" 참조 {nm} {a['gold']}건 중 {tp[c]}건 잡음(재현율 {a['recall']}), 놓침 {a['gold'] - tp[c]}건")
neu_ok = hit - tp["neg"] - tp["pos"]
print(f"  중립: 맞힌 {neu_ok}건 / 참조 중립 {n - acc['neg']['gold'] - acc['pos']['gold']}건 / 규칙 중립 {n - acc['neg']['pred'] - acc['pos']['pred']}건")
# 행·열 합을 지키는 한 가지 배치(빗나간 칸의 나눔은 저장값만으로 하나로 정해지지 않는다)
cells = {(-1, -1): 52, (-1, 1): 3, (-1, 0): 10, (1, 1): 17, (1, 0): 8,
         (0, 0): 164, (0, -1): 30, (0, 1): 16}
pairs = [k for k, v in cells.items() for _ in range(v)]
print("  metrics() 재실행:", ev["metrics"](pairs))

# 2) 태깅: 표본 186건 + 사람 판정(틀린 번호) -> 오분류율
sample, wrong = load("out", "tag_sample.json"), load("data", "tag_labels.json")
n1 = sum(len(v) for v in sample.values())
w1 = sum(len(v) for v in wrong.values())
print(f"\n[태깅] 저장된 표본 {n1}건, 사람이 틀렸다고 판정 {w1}건 -> 오분류율 {w1 / n1:.3f}")
# 같은 표본에 지금의 tag() 를 다시 대면, 주제가 떨어져 나간 제목은 표본에서 빠진다
kept = lost_w = lost_c = 0
for g, xs in sample.items():
    for i, x in enumerate(xs):
        if g in nd["tag"](x["title"], x["lang"]):
            kept += 1
        elif i in wrong.get(g, []):
            lost_w += 1
        else:
            lost_c += 1
w2 = w1 - lost_w
print(f"  지금 규칙으로 다시 태깅: 남은 {kept}건, 빠진 틀린 판정 {lost_w}건, 빠진 맞은 판정 {lost_c}건")
print(f"  -> 오분류 {w2}/{kept} = {w2 / kept:.3f}, 화면 값 = 100 - {w2 / kept * 100:.1f} = {100 - w2 / kept * 100:.1f}%")
for s in load("out", "tag_accuracy.json")["samples"]:
    print(f"  저장 기록: {s['label'][:12]:<12} n={s['n']} 틀림={s['wrong']} 오분류율={s['error_rate']}")
print("  주제별 표본/틀림:", ", ".join(f"{g} {len(xs)}/{len(wrong.get(g, []))}" for g, xs in sample.items()))
