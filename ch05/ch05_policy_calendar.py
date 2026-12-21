# 5장: 정책 캘린더(news_derive.py:135-150)를 기준일 2026-11-19 로 다시 돌려 out/policy_calendar.json 과 견주고,
# 정책 일정 보드(ext5.py:97-124)의 네 묶음·막대 길이와 홈 카드(build.py:412)의 세 줄을 다시 만든다.
import os, sys, json, math, datetime as dt
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch05/out/ 의 출력 파일을 읽으면 된다."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
J = lambda *p: json.load(open(ROOT.joinpath(*p), encoding="utf8"))

saved = J("out", "policy_calendar.json")
today = saved["asof"][:10]                      # 배치가 돈 날(UTC) = 2026-11-19
cal = J("data", "calendar_raw.json")["events"]
byd = {}
for n in J("data", "assembly_noti.json")["items"]:
    if n.get("end"): byd[n["end"]] = byd.get(n["end"], 0) + 1
cal = cal + [{"bank": "국회", "kind": "입법예고 의견 마감", "date": d, "importance": 1, "count": c} for d, c in byd.items()]
t0 = dt.date.fromisoformat(today); ev = []
for e in cal:
    n = (dt.date.fromisoformat(e["date"]) - t0).days
    if n < 0 or n > 120: continue
    ev.append({**e, "days_left": n, "imminence": round(e["importance"] * math.exp(-n / 7), 3)})
ev.sort(key=lambda e: e["date"])
past = sum(1 for e in cal if e["date"] < today); far = sum(1 for e in cal if (dt.date.fromisoformat(e["date"]) - t0).days > 120)
print(f"기준일 {today}: 원본 {len(cal)}건 → 지난 일정 {past}건·120일 밖 {far}건 제외 → {len(ev)}건")
same = [(a["date"], a["bank"], a["imminence"]) for a in ev] == [(b["date"], b["bank"], b["imminence"]) for b in saved["events"]]
print("저장된 policy_calendar.json 과 날짜·기관·임박도 모두 같은가:", same)
print("빈칸 사유:", saved["missing"])

print("\n임박도 큰 순 상위 8")
for e in sorted(ev, key=lambda e: -e["imminence"])[:8]:
    lab = f"국회 {e['count']}건" if e["bank"] == "국회" else f"{e['bank']} {e['kind']}"
    print(f"  {e['date']} D-{e['days_left']:<3} 중요도 {e['importance']}  I={e['imminence']:.3f}  {lab}")

# 보드: 7일 이내 / 30일 / 60일 / 그 뒤, 국회는 묶음마다 한 장으로 합침
cols = {"이번 주(7일 이내)": [], "다음 30일": [], "31~60일": [], "61일 이후": []}
for e in ev:
    n = e["days_left"]; k = list(cols)[0 if n <= 7 else 1 if n <= 30 else 2 if n <= 60 else 3]; cols[k].append(e)
print("\n보드 네 묶음")
for k, v in cols.items():
    asm = [e for e in v if e["bank"] == "국회"]; oth = [e for e in v if e["bank"] != "국회"]
    a = f"국회 {sum(e['count'] for e in asm)}건(D-{asm[0]['days_left']}~{asm[-1]['days_left']}, {len(asm)}개 날짜) + " if asm else ""
    print(f"  {k:<12} {a}회의 {len(oth)}장" + (": " + ", ".join(f"{e['bank']} D-{e['days_left']} 막대 {min(100, e['imminence'] / 1.5 * 100):.0f}%" for e in oth[:4]) if oth else ""))
wk = [e for e in cols["이번 주(7일 이내)"] if e["bank"] == "국회"]
print("  7일 이내 날짜별 건수:", " ".join(f"D-{e['days_left']} {e['count']}" for e in wk))

home = [x for x in ev if x["bank"] != "국회"][:3]
imm3 = sorted([x for x in ev if x["bank"] != "국회"], key=lambda e: -e["imminence"])[:3]
print("\n홈 '다가오는 정책 일정'(국회 제외, 날짜순 앞 3개):", ", ".join(f"{e['bank']} D-{e['days_left']}" for e in home))
print("같은 후보를 임박도 순으로 줄 세우면           :", ", ".join(f"{e['bank']} D-{e['days_left']}" for e in imm3))
d26 = [e for e in ev if e["date"] == "2026-11-26"]
print("11-26 같은 날 일정:", ", ".join(f"{e['bank']} I={e['imminence']}" for e in d26))
