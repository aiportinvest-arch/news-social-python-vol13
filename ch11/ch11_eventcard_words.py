# A12 내 사건 카드: eventcard.html 의 낱말 사전(EV·MEMO)과
# parse()를 그대로 잘라 node 로 돌린다.
import os, sys, json, subprocess, shutil
from pathlib import Path

if "AIPORT_ROOT" not in os.environ or not shutil.which("node"):
    print("사이트 소스나 node 가 없으면 ch11/out/ 의"
          " 출력 파일을 읽으면 된다.")
    sys.exit(2)
h = (Path(os.environ["AIPORT_ROOT"])
     / "site2/analysis_src/research/ko/eventcard.html"
     ).read_text(encoding="utf8")
a = h.index("const EV=[")
b = h.index("return out}", a) + len("return out}")
print("잘라 낸 화면 코드", h[a:b].count("\n") + 1, "줄")
S = ["연준 첫 인상", "상호관세 발표", "유가 급락", "은행 파산",
     "스테이블코인 붕괴", "규제지역 해제", "실적 쇼크",
     "최고경영자 복귀", "환매 제한", "엔 캐리 청산", "엔화 개입",
     "재정 쇼크", "연준 첫 인하", "전쟁 발발", "현물 ETF 승인",
     "휴전 협상 결렬",
     "상호관세 전면 부과 발표", "휴전 가능성 검토",
     "일본은행 금리 인상 뒤 엔 캐리 청산"]
js = """const L=o=>o.ko;
%s
const P=EV.filter(e=>!e.key.startsWith('m_'));
console.log('확률 묶음 '+P.length+' · 기록 묶음 '+(EV.length-P.length));
for(const t of %s){const h=parse(t);
 const d=h.map(x=>{const e=EV.find(y=>y.id===x.ev);
  if(e.key.startsWith('m_'))return e.n.ko+'·기록만';
  if(e.key==='neu')return e.n.ko+(e.s>0?' +':' −')+'0.05%%p';
  return e.n.ko+' +'+x.pp+'%%p'});
 const k=!h.length?'자유 메모':d.some(x=>!x.endsWith('기록만'))
  ?'확률 반영':'기록';
 if(k!=='기록')console.log(t+' | '+k+' | '+(d.join(' / ')||'-'))}
""" % (h[a:b], json.dumps(S, ensure_ascii=False))
r = subprocess.run(["node", "-e", js], capture_output=True,
                   text=True, encoding="utf8")
print(r.stdout.rstrip(), r.stderr.rstrip())
lines = r.stdout.splitlines()[1:]
shown = [l.split(" | ")[1] for l in lines[:5]]
print("앞 15건: 기록", 15 - len(shown), "· 그 밖",
      {k: shown.count(k) for k in ("확률 반영", "자유 메모")})
print("'첫 인상' 낱말:", "첫 인상" in h[a:b],
      "· '첫 인하' 낱말:", "첫 인하" in h[a:b])
