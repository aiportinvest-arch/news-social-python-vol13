# ch21_museum_crypto.py — 사건 박물관의 '가상자산' 유형 네 건을 카드 값과 주간 비트코인 값으로 다시 읽는다.
# 읽는 파일: out/event_library.json (사건 43건 + 2000년부터의 주 1회 시계열)
import os, sys, json, bisect
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch21/out/ch21_museum_crypto.txt 를 읽으면 된다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
LIB = json.loads((ROOT / "out" / "event_library.json").read_text(encoding="utf-8"))
EV = LIB["events"]
W, BTC = LIB["weeks"], LIB["series"]["btc"]


def at(path, t):
    """경로 배열은 t=-10..+60 거래일, 칸 번호 = t + 10."""
    return None if path is None else path[t + 10]


def same_type_median(e, t):
    """site.js 의 select() 와 같은 규칙: 같은 유형·자기 제외·S&P500 경로 있음·검수됨."""
    same = [z for z in EV if z["type"] == e["type"] and z["id"] != e["id"] and z["spx"] and z["review"] == "ok"]
    vs = sorted(at(z["spx"], t) for z in same)
    n = len(vs)
    if not n:
        return None, []
    m = vs[(n - 1) // 2] if n % 2 else (vs[n // 2 - 1] + vs[n // 2]) / 2
    return m, [z["id"] for z in same]


def btc_weeks(date, ks):
    """사건일 직전 금요일을 0으로 두고 k주 뒤 비트코인 변화(%)."""
    b = bisect.bisect_left(W, date) - 1
    base = BTC[b]
    return W[b], {k: round((BTC[b + k] / base - 1) * 100, 1) for k in ks}


print("자료 기준 시각:", LIB["asof"][:10], "· 사건", LIB["n"], "건 · 검수됨", LIB["reviewed"], "건")
print("주간 시계열:", W[0], "~", W[-1], f"({len(W)}주)")
print()
crypto = [e for e in EV if e["type"] == "crypto"]
print("[1] 같은 '가상자산' 유형 카드 값")
print(f"{'id':4} {'날짜':10} {'당시 국면':22} {'10년물+5일':>9} {'S&P+20일':>8} {'S&P+60일':>8} {'유형중앙+20':>10}")
for e in crypto:
    r = e["reg"]
    med, ids = same_type_median(e, 20)
    print(f"{e['id']:4} {e['date']} {r['rate']+'·'+r['vol']+'·'+r['cycle']:22} "
          f"{at(e['ust'], 5):+8.0f}bp {at(e['spx'], 20):+7.2f}% {at(e['spx'], 60):+7.2f}% "
          f"{med:+9.2f}% ({'·'.join(ids)})")
print()
print("[2] 카드의 시세 확인 문장(evid)")
for e in crypto:
    print(f"  {e['id']}: {e['evid']}")
print()
print("[3] 주간 비트코인: 사건 직전 금요일 = 0")
res = {}
for e in crypto:
    b, v = btc_weeks(e["date"], [1, 2, 3, 4, 13])
    res[e["id"]] = v
    print(f"  {e['id']} 기준 {b} → +1주 {v[1]:+6.1f}% +4주 {v[4]:+6.1f}% +13주 {v[13]:+6.1f}%")
e10 = res["E10"]
print(f"  E10 첫 4주 범위: {min(e10[k] for k in (1, 2, 3, 4)):+.1f}% ~ {max(e10[k] for k in (1, 2, 3, 4)):+.1f}%")
print()
print("[4] 평균 하나로 줄이면")
a, b = res["E09"][13] / 100, res["E10"][13] / 100
print(f"  E09·E10 13주 값의 산술 평균: {(a + b) / 2 * 100:+.1f}%")
print(f"  두 경로를 차례로 겪었다면: (1{a:+.3f})×(1{b:+.3f})−1 = {((1 + a) * (1 + b) - 1) * 100:+.1f}%")
four = [res[k][13] for k in ("X22", "E09", "X24", "E10")]
print(f"  네 건 13주 값의 범위: {min(four):+.1f}% ~ {max(four):+.1f}% (폭 {max(four) - min(four):.1f}%p)")
print()
NOW = json.loads((ROOT / "out" / "case_library.json").read_text(encoding="utf-8"))["now"]
print("[5] 국면 세 칸: 두 사건 대 '지금'(", NOW["asof"], ")")
x = [e for e in EV if e["id"] == "E10"][0]["reg"]
y = [e for e in EV if e["id"] == "E09"][0]["reg"]
for k in ("rate", "vol", "cycle"):
    z = NOW["regime"][k]
    print(f"  {k:5}: E09 {y[k]:6}{'=' if y[k] == z else '≠'} | E10 {x[k]:6}{'=' if x[k] == z else '≠'} | 지금 {z}")
