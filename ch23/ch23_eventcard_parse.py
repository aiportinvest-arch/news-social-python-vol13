# ch23_eventcard_parse.py — 내 사건 카드(A12) 화면의 낱말 사전과 parse() 를 화면 파일에서 그대로 잘라 node 로 돌린다.
# 읽는 파일: site2/analysis_src/research/eventcard.html (const EV=[ … function parse(t){…} 부분만)
import os, sys, json, shutil, subprocess
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch23/out/ch23_eventcard_parse.txt 를 읽으면 된다.")
    sys.exit(2)
if not shutil.which("node"):
    print("node 가 없다. ch23/out/ch23_eventcard_parse.txt 를 읽으면 된다.")
    sys.exit(2)
html = (Path(os.environ["AIPORT_ROOT"]) / "site2" / "analysis_src" / "research" / "eventcard.html").read_text(encoding="utf-8")
a = html.index("const EV=[")
b = html.index("return out}", a) + len("return out}")
core = html[a:b]
print(f"잘라 낸 사전·해석 코드: {core.count(chr(10)) + 1}줄, {len(core)}자")

SENT = ["대형 스테이블코인 디페그", "규제지역 해제 대책 발표", "대형 기술기업 실적 쇼크", "최고경영자 복귀",
        "CEO 해임 소문", "연준 금리 인상 가능성 시사", "관세 철폐 합의문 서명", "AI 기업 이사회 내분"]
js = core + """
const kind = id => { const e = EV.find(x => x.id === id); return e.key.startsWith('m_') ? '기록만' : (e.key === 'neu' ? '중립금리 ' + (e.s > 0 ? '+' : '−') + '0.05%p' : (e.s > 0 ? '+' : '−') + '확률'); };
const S = JSON.parse(require('fs').readFileSync(0, 'utf8'));
console.log(JSON.stringify(S.map(t => parse(t).map(h => [h.ev, h.pp, kind(h.ev)]))));
console.log(JSON.stringify({ total: EV.length, memo: EV.filter(e => e.key.startsWith('m_')).length }));
"""
tmp = Path(__file__).with_name("out") / "_ch23_eventcard.cjs"   # 실행용 임시 파일(try/out 아래, 끝나면 지움)
tmp.write_text(js, encoding="utf-8")
try:
    r = subprocess.run(["node", str(tmp)], input=json.dumps(SENT, ensure_ascii=False), capture_output=True, text=True, encoding="utf-8")
finally:
    tmp.unlink()
if r.returncode:
    print(r.stderr)
    sys.exit(1)
res, cnt = [json.loads(x) for x in r.stdout.strip().splitlines()]
print(f"사전 항목 {cnt['total']}개 중 '기록만'(확률 반영 없음) {cnt['memo']}개\n")
for t, hs in zip(SENT, res):
    if not hs:
        desc = "사전 밖 → 자유 메모(기록만)"
    else:
        desc = " · ".join(f"{ev}({kd}, 세기 {pp}%p)" for ev, pp, kd in hs)
    print(f"  {t:22} → {desc}")
