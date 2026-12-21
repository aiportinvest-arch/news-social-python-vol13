# ch02_tag_score.py - 사이트의 주제 태깅(news_derive.tag)과 분위기 점수(sentiment.score)를
# 원래 코드 그대로 불러 가상 제목에 대 보고, 수집된 연준 보도자료 제목에도 대 본다.
# 읽는 자료: AIPORT_ROOT/collectors/news_derive.py(필요한 이름만 뽑아 실행), sentiment.py,
#            AIPORT_ROOT/data/items.jsonl(연준 보도자료 줄만 센다)
import ast
import json
import os
import re
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch02/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
COL = Path(os.environ["AIPORT_ROOT"]) / "collectors"

# news_derive.py 를 import 하면 출력 폴더를 만드는 줄이 돈다. 필요한 정의만 골라 실행한다.
KEEP = {"TOPICS", "WEAK", "ENT", "_RX", "_rx", "_NOPRE", "_hit", "tag"}
src = (COL / "news_derive.py").read_text(encoding="utf8")
nodes = [n for n in ast.parse(src).body
         if (isinstance(n, ast.FunctionDef) and n.name in KEEP)
         or (isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") in KEEP)]
nd = {"re": re}
exec(compile(ast.Module(body=nodes, type_ignores=[]), "news_derive.py", "exec"), nd)
sys.path.insert(0, str(COL))
import sentiment as S  # noqa: E402  (re 만 쓰는 작은 모듈이라 그대로 불러도 부작용이 없다)

print("주제", len(nd["TOPICS"]), "개, 약한 키워드", len(nd["WEAK"]), "개")

TITLES = [  # (가상 제목, 언어)
    ("가격 인하 행사 시작", "ko"),
    ("배우 A씨 결혼, 신혼집 아파트 공개", "ko"),
    ("청주가정법원 신청사 이전", "ko"),
    ("전세계 증시 동반 상승", "ko"),
    ("Gold and oil rally on weaker data", "en"),
    ("Oil slips as dollar firms - Example Wire", "en"),
    ("Federal Reserve Board announces termination of enforcement action with Example Bank", "en"),
]
print("\n[tag] 제목 -> 주제")
for title, lang in TITLES:
    print(f"  {title[:44]:<44} -> {nd['tag'](title, lang) or '없음'}")


print("\n[score] 제목 -> 점수(구 2점, 낱말 1점, 부정이 크면 -1)")
for title, lang in [("금리 인상 우려에 증시 급락", "ko"), ("경기 침체 우려에도 상승·회복", "ko"),
                    ("원화 강세로 수입 물가 안정", "ko"), ("Stocks fall, then rebound to record high", "en"),
                    ("집값 급등에 대출 규제 강화", "ko")]:
    print(f"  {title:<42} -> {S.score(title, lang):+d}")
print("'급등'은 부정 사전에, '급증'은 긍정 사전에 있다:", "급등" in S.NEG_KO, "급증" in S.POS_KO)

# 실제 자료: 연준 보도자료(fed_press) 제목이 어느 주제로 들어갔나
xs = [json.loads(line) for line in (COL.parent / "data" / "items.jsonl").read_text(encoding="utf8").splitlines() if line.strip()]
fp = [x for x in xs if x["src"] == "fed_press"]
sup = re.compile(r"enforcement action|approval of (an |two )?applications?|termination of", re.I)
rate = [x for x in fp if "금리·통화정책" in nd["tag"](x["title"], "en")]
print("\n[실제] items.jsonl", len(xs), "줄 가운데 연준 보도자료", len(fp), "줄")
print("  금리·통화정책으로 들어간 줄:", len(rate), "| 그 가운데 은행 감독 공지(집행·승인·종료):", sum(1 for x in rate if sup.search(x["title"])))
mins = [x for x in fp if x["title"].startswith("Minutes of the Federal Open Market Committee")]
print("  FOMC 의사록 공개 줄:", len(mins), "| 주제가 붙은 줄:", sum(1 for x in mins if nd["tag"](x["title"], "en")))
print("  예:", mins[0]["title"] if mins else "-", "->", nd["tag"](mins[0]["title"], "en") if mins else "-")
