# ch24_sentence_ok.py - 범위 엔진의 문장 검사(sentence_ok)와 문구 틀(template_sentence)을
# 여러 문장에 대 본다. 결과 묶음 res 는 ch24_range_cov.py 출력의 '모든 날' 값을 손으로 옮긴 것이다.
import importlib.util, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없습니다. 사이트 소스가 없으면 ch24/out/ 의 출력 파일을 읽으면 된다."); sys.exit(2)
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("range_engine", Path(os.environ["AIPORT_ROOT"]) / "case_worker/range_engine.py")
RG = importlib.util.module_from_spec(spec); spec.loader.exec_module(RG)

S = {"name": "all", "n": 487, "thin": False,
     "end": {"med": 3.0, "lo": -5.6, "hi": 9.4, "alo": -5.2, "ahi": 10.1},
     "cov": {"raw": 75.3, "online": 79.5, "tests": 474, "eff": 158}}
res = {"sets": [S]}

tpl = RG.template_sentence(res, 0, "ko")
cases = [
    ("문구 틀 그대로", tpl),
    ("범위만 다시 쓴 문장", "과거 ‘모든 날’ 487번에서 60거래일 뒤 S&P500 변화는 가운데 80%가 −5.6%에서 +9.4% 사이였다."),
    ("'앞으로'가 든 문장", "앞으로 60거래일 S&P500 변화는 −5.6%에서 +9.4% 사이일 것이다."),
    ("없는 숫자(12%)", "487번 가운데 80%는 −5.6%에서 +9.4% 사이였고 최악은 −12%였다."),
    ("중앙값만 말한 문장", "과거 487번의 60거래일 뒤 중앙값은 +3.0%였다."),
    ("포함률을 문장에 쓴 경우", "487번 가운데 80%는 −5.6%~+9.4%였고, 이 범위의 포함률은 75%였다."),
    ("부호를 뒤집은 문장", "487번 가운데 80%는 +5.6%에서 +9.4% 사이였다."),
    ("80을 다른 뜻으로 쓴 문장", "487번 가운데 가운데 몫은 −5.6%~+9.4%였고 응답자 80명이 같은 답을 냈다."),
]
for name, txt in cases:
    ban = RG.BANNED.search(txt)
    print(f"{'통과' if RG.sentence_ok(txt, res, 0) else '거부'} | {name}" + (f" (금지 표현 '{ban.group(0)}')" if ban else ""))

# 숫자 검사에 쓰이는 허용 집합을 그대로 만들어 본다(sentence_ok 251~253줄과 같은 식)
E, c = S["end"], S["cov"]
allowed = {c.get("eff", 0), S["n"], abs(E["lo"]), abs(E["hi"]), abs(E["med"]), abs(E["alo"]), abs(E["ahi"]), 60, 80, 90, 10, 20, 5, 95, 3, 252, 500}
for k in ("raw", "online"):
    allowed |= {round(c[k]), round(c[k], 1), int(c[k])}
print("\n허용 숫자:", sorted(allowed))
print("문구 틀에 든 숫자:", RG.re.findall(r"\d+(?:\.\d+)?", tpl))

# 표본이 적을 때 꼬리 문장(tail_sentence)은 포함률 숫자를 빼고 이유만 쓴다
thin = dict(S, n=27, thin=False, cov={"raw": 33.3, "online": 40.0, "tests": 15, "eff": 5})
print("\n독립 표본 5개일 때 꼬리 문장:", RG.tail_sentence(thin, "ko").strip())
