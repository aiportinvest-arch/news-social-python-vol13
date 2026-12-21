# 사례 비교실 숫자 다시 구하기: out/case_library.json → 유형별 평균·중앙값·오른 비율, '경영진 복귀' 화면 문장
import os, sys, json, statistics as st
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없습니다. 사이트 소스가 없으면 ch08/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
CL = json.loads((ROOT / "out" / "case_library.json").read_text(encoding="utf8"))
NOW = CL["now"]["regime"]
print("만든 때", CL["asof"][:10], "· 지금 국면", NOW, "· 기준일", CL["now"]["asof"])


def at(c, t):          # path = [[t, 값], ...] 에서 t 의 값
    return dict(c["path"])[t]


def f1(v):
    return ("+" if v >= 0 else "−") + f"{abs(v):.1f}%"


print("\n유형         n  평균20 평균60 중앙60 오른60  최저60 최고60")
for k, ty in CL["types"].items():
    cs = ty["cases"]
    v20 = [at(c, 20) for c in cs]
    v60 = [at(c, 60) for c in cs]
    up = sum(v > 0 for v in v60)
    print(f"{k:11s} {len(cs):2d} {st.mean(v20):+7.2f}{st.mean(v60):+7.2f}{st.median(v60):+7.2f}  {up:>2d}/{len(cs):<3d}{min(v60):+7.2f}{max(v60):+7.2f}")

# 화면 첫 탭 '경영진 복귀'
cs = CL["types"]["exec_return"]["cases"]
v60 = [at(c, 60) for c in cs]
print("\n[경영진 복귀] 사건일:", ", ".join(c["date"] for c in cs))
print("+60일 값:", ", ".join(f"{v:+.2f}" for v in v60))
m = st.mean(v60)
print("평균", f"{m:+.3f}", "→ 화면", f1(m), "· 중앙값", f1(st.median(v60)), "· 플러스", sum(v > 0 for v in v60), "/", len(v60))
worst = min(range(len(v60)), key=lambda i: v60[i])
rest = [v for i, v in enumerate(v60) if i != worst]
print("가장 나쁜 한 건", f"{v60[worst]:+.2f}", "을 빼면 평균", f"{st.mean(rest):+.3f}", "· 그 한 건이 평균에 준 몫", f"{v60[worst] / len(v60):+.2f}%p")

# 날별 평균선(site.js meanArr)과 +20일
mean_path = [st.mean(c["path"][i][1] for c in cs) for i in range(len(cs[0]["path"]))]
print("평균선 +20일", f1(mean_path[30]), "· +60일", f1(mean_path[70]), "· 점 수", len(mean_path))

# '같은 점' 문장: 금리·변동성·경기 판정이 지금과 같은 사례 수
same = [sum(c["regime"][k] == NOW[k] for c in cs) for k in ("rate", "vol")]
same.append(sum(("수축" in c["regime"]["cycle"]) == ("수축" in NOW["cycle"]) for c in cs))
print(f"같은 점: 금리 {same[0]}/{len(cs)} · 변동성 {same[1]}/{len(cs)} · 경기 {same[2]}/{len(cs)}")
print("다른 점: +60일 범위", f1(min(v60)), "~", f1(max(v60)))

# FOMC 첫 인상이 '동결기'로 찍히는 이유: 6개월 전 대비 정책금리 변화가 0.25%p 를 넘지 않았다
f0 = CL["types"]["fomc"]["cases"][0]
ff = dict(f0["ff"])
print("\n[FOMC", f0["date"] + "] 국면", f0["regime"]["rate"], "· 연방기금금리 t-10", ff[-10], "→ t+60", ff[60])

# 주제별 사례(topic_compare.json): 3건 미만인데 thin 표시가 없는 유형 — 화면은 thin 일 때만 평균선을 뺀다
TC = json.loads((ROOT / "out" / "topic_compare.json").read_text(encoding="utf8"))
for name, tv in TC["topics"].items():
    for ty in tv["types"]:
        if len(ty["cases"]) < 3:
            print(f"[주제 {name}] 유형 {ty['key']} 사례 {len(ty['cases'])}건 · thin 표시 {ty.get('thin', False)}")
print("사례가 하나도 없는 주제:", [n for n, tv in TC["topics"].items() if not tv["types"]])
