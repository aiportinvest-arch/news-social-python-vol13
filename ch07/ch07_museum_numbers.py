# 사건 박물관 카드 숫자 다시 읽기: out/event_library.json 에서 E04 카드와 같은 유형 중앙값을 site.js 규칙대로 구한다
import os, sys, json
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없습니다. 사이트 소스가 없으면 ch07/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
D = json.loads((ROOT / "out" / "event_library.json").read_text(encoding="utf8"))
EV = D["events"]

print("사건 수", D["n"], "· 검수됨", D["reviewed"], "· 경로 없는 사건", sum(1 for e in EV if e["spx"] is None))


def t(i):            # 경로 배열의 자리 i → 사건 기준 거래일 t (자리 0 = t-10, 자리 10 = t0)
    return i - 10


def f1(v, u=""):     # site.js f1 과 같은 표기
    return ("+" if v >= 0 else "−") + f"{abs(v):.1f}" + u


e = next(x for x in EV if x["id"] == "E04")
print("\n[E04]", e["date"], e["type"], e["ko"])
print("경로 길이", len(e["spx"]), "· 자리 0 =", "t" + str(t(0)), "· 자리 70 =", "t+" + str(t(70)))
print("S&P500  t-10", e["spx"][0], "· t-1", e["spx"][9], "· t0", e["spx"][10], "· t+20", e["spx"][30], "· t+60", e["spx"][70])
print("카드 숫자: 직전 VIX", f"{e['vix'][9]:.1f}", "· 10년물 +5일", f1(e["ust"][15], "bp"),
      "· 원/달러 +5일", f1(e["krw"][15], "%"), "· S&P +20일", f1(e["spx"][30], "%"), "· S&P +60일", f1(e["spx"][70], "%"))
print("근거 줄:", e["evid"])
print("당시 국면:", e["reg"])

# site.js select(): 같은 유형·자기 제외·경로 있음·검수됨 → 날마다 중앙값
same = [z for z in EV if z["type"] == e["type"] and z["id"] != e["id"] and z["spx"] and z["review"] == "ok"]
print("\n같은 유형 사건", len(same), "건:", ", ".join(z["id"] + " " + z["date"] for z in same))
med = []
for i in range(71):
    vs = sorted(z["spx"][i] for z in same)
    n = len(vs)
    med.append(vs[(n - 1) // 2] if n % 2 else (vs[n // 2 - 1] + vs[n // 2]) / 2)
print("같은 유형 중앙값 t+20", f1(med[30], "%"), "· t+60", f1(med[70], "%"))
print("  각 사건 t+20:", [z["spx"][30] for z in same])
