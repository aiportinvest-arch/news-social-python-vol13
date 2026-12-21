# ch25_source_state.py - 원천 현황 화면(sources.html)의 상태 판정(site2/ext5.py sources_x)을 옮겨
# 저장된 수집 상태 파일로 다시 판정하고, 기준 시각을 늦추면 판정이 어떻게 바뀌는지 본다.
# 읽는 파일: out/source_status.json, data/status.json, out/social_rank.json, out/issue_freq.json
import datetime as dt, json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없습니다. 사이트 소스가 없으면 ch25/out/ 의 출력 파일을 읽으면 된다."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
J = lambda p: json.loads((ROOT / p).read_text(encoding="utf8"))
ST, STS, SR, ISS = J("out/source_status.json"), J("data/status.json"), J("out/social_rank.json"), J("out/issue_freq.json")

# build.py 의 SRCS 와 같은 목록 + ext24.py 가 덧붙이는 유튜브 한 줄
SRCS = [{"id": r["src"], "n": r.get("n_items") or 0, "ok": r.get("http") == 200, "cat": r.get("category"),
         "every": r.get("every_min"), "http": r.get("http")} for r in ST["sources"]]
yv = str(SR["status"].get("youtube", ""))
SRCS.append({"id": "youtube", "n": 0, "ok": yv.startswith("정상"), "cat": "social", "every": 1440, "http": 200})
pdt = lambda s: dt.datetime.fromisoformat(s) if s else None

def judge(s, now):                            # ext5.py sources_x 의 판정 부분
    st = STS.get(s["id"], {}); ltry = pdt(st.get("last_try"))
    lok = pdt(st.get("last_ok") or next((r.get("last_ok") for r in ST["sources"] if r["src"] == s["id"]), "") or "")
    ev = s["every"] or 60; ref = ltry or lok
    ratio = ((now - ref).total_seconds() / 60 / ev) if ref else 99
    k = "fresh" if ratio <= 2 else "late" if ratio <= 6 else "old"
    lab = "신선" if (k == "fresh" and s["ok"]) else ("응답 실패" if not s["ok"] else "응답 성공(지연)" if k == "late" else "응답 성공(오래됨)")
    return ratio, lab, ("last_try" if ltry else "last_ok" if lok else "없음")

NOW = pdt(ISS["asof"])                         # 상태 판정 기준 = 자료 수집 시각(빌드 시각 아님)
print(f"판정 기준 시각 {NOW:%Y-%m-%d %H:%M} UTC, 원천 {len(SRCS)}곳, 응답 200 = {sum(s['ok'] for s in SRCS)}곳")
print(f"유튜브 수집기 상태 문자열: '{yv}'")
fresh = []
for s in SRCS:
    r, lab, ref = judge(s, NOW)
    if lab == "신선": fresh.append((r, s["id"], ref)); continue
    print(f"  {s['id']:<14} 주기 {s['every']}분, 응답 {s['http']}, 배수 {r:.2f}, 기준값 {ref} -> {lab}")
top = max(fresh)
print(f"  신선 {len(fresh)}곳: 배수 최대 {top[0]:.2f}({top[1]}),"
      f" 마지막 성공 시각으로 판정한 곳 {[i for _, i, ref in fresh if ref == 'last_ok']}")

print("\n기준 시각을 늦출 때 판정 개수")
for name, h in (("수집 직후", 0), ("+12시간", 12), ("+3.7일", 89), ("+32일", 32 * 24)):
    cnt = {}
    for s in SRCS:
        lab = judge(s, NOW + dt.timedelta(hours=h))[1]; cnt[lab] = cnt.get(lab, 0) + 1
    print(f"  {name:<8} {cnt}")
