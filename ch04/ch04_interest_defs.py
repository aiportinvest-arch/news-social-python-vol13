# 4장: '검색 관심 변화'라는 같은 이름의 세 계산을 저장된 네이버 지수로 나란히 돌리고, 소셜 릴 급상승을 다시 계산한다.
#  A news_derive.py:204  마지막 값 ÷ 직전 7개 평균      (확산 릴 장면 2 '직전 7일 대비')
#  B ext8.py:23          마지막 값 ÷ 8번째 전 값(하루치) (뉴스 터미널·국면·소셜 '7일 전 대비')
#  C social_rank.py:135  최근 3개 평균 ÷ 그 앞 7개 평균 (소셜 릴 '급상승')
import os, sys, json, statistics as st
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch04/out/ 의 출력 파일을 읽으면 된다."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])

def chg_A(v): prev = st.mean(v[-8:-1]); return (v[-1] - prev) / prev * 100 if prev else None
def chg_B(v): return (v[-1] / v[-8] - 1) * 100 if v[-8] else 0
def chg_C(v): pv = sum(v[-10:-3]) / 7; return (sum(v[-3:]) / 3 / pv - 1) * 100 if pv else None

N = json.load(open(ROOT / "data" / "naver_trend.json", encoding="utf8"))
S = {g["group"]: g for g in json.load(open(ROOT / "out" / "search_interest.json", encoding="utf8"))["groups"]}
print("주제 10그룹 (data/naver_trend.json, 갱신", N["asof"][5:16], "UTC)")
print(f"{'그룹':<6}{'마지막':>8}{'A 직전7평균':>11}{'B 7일전':>9}{'C 3/7':>8}{'저장 A':>8}")
for g, ser in N["groups"].items():
    v = [x["ratio"] for x in ser]
    print(f"{g:<6}{v[-1]:>8.2f}{chg_A(v):>+10.1f}%{chg_B(v):>+8.0f}%{chg_C(v):>+7.1f}%{S[g]['change_pct']:>+7.1f}%")

v = [x["ratio"] for x in N["groups"]["금리"]]
print("\n'금리' 마지막 9일:", [round(x, 3) for x in v[-9:]])
print(f"  A = {v[-1]:.3f} ÷ {st.mean(v[-8:-1]):.3f} - 1  → 확산 릴 문장의 {chg_A(v):+.0f}%")
print(f"  B = {v[-1]:.3f} ÷ {v[-8]:.3f} - 1  → 터미널 카드의 {chg_B(v):+.0f}%")
print(f"  같은 그룹 최댓값 {max(v):.1f}, 마지막 값 {v[-1]:.2f} → 최댓값의 {v[-1] / max(v) * 100:.1f}%")

# 소셜 릴 급상승: 36개 키워드(앵커 '금리' 환산) 중 지수 3 이상만, surge 큰 순 5개(ext.py:317)
R = json.load(open(ROOT / "out" / "social_rank.json", encoding="utf8"))
rows = R["src"]["naver_datalab"]; ser = R["naver_series"]
top = sorted([r for r in rows if r["index"] >= 3], key=lambda r: -(r.get("surge") or -999))[:5]
cut = [r for r in rows if r["index"] < 3]
print(f"\n소셜 릴 급상승(갱신 {R['asof'][5:16]} UTC): 키워드 {len(rows)}개 중 지수 3 미만 {len(cut)}개 제외")
mask = lambda t: t if t in ("코스피", "주가", "금값", "나스닥", "환율", "달러", "비트코인") else "(기업명)"
for i, r in enumerate(top, 1):
    s = ser.get(r["term"]); re_c = chg_C(s) if s and len(s) >= 10 else None
    print(f"  {i}. {mask(r['term']):<6} 지수 {r['index']:>6.2f}  저장 surge {r['surge']:+6.1f}%  다시 계산 {re_c:+6.1f}%")
big = max(cut, key=lambda r: r.get("surge") or -999)
print(f"  제외된 것 중 surge 최대: 지수 {big['index']:.2f}, surge {big['surge']:+.1f}%")
