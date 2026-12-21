# 가상 자료: 다섯 사례 중 한 건이 무너질 때 평균선과 중앙값선이 어떻게 갈리는지 본다(실제 성과 아님)
import random, statistics as st

random.seed(8)
T = list(range(-10, 61))                       # 화면과 같은 71점, t=-1 이 기준(0)


def case(drift, crash_at=None, crash=0.0):
    v, out = 0.0, []
    for t in T:
        if t >= 0:
            v += drift + random.gauss(0, 0.8)
            if crash_at is not None and t == crash_at:
                v += crash
        out.append(0.0 if t == -1 else round(v if t >= 0 else random.gauss(0, 1.5), 2))
    return out


cases = [case(0.08), case(0.05), case(0.10), case(-0.02), case(0.04, crash_at=25, crash=-30)]


def mean_arr(cs):                              # site.js meanArr 와 같은 계산(단순 평균)
    cs = [c for c in cs if c]
    return [sum(c[i] for c in cs) / len(cs) for i in range(len(cs[0]))]


def median_arr(cs):
    return [st.median(c[i] for c in cs) for i in range(len(cs[0]))]


m, md = mean_arr(cases), median_arr(cases)
i20, i60 = T.index(20), T.index(60)
print("가상 사례 5건 +60일:", [c[i60] for c in cases])
print(f"평균선 +20 {m[i20]:+.2f} · +60 {m[i60]:+.2f}")
print(f"중앙값선 +20 {md[i20]:+.2f} · +60 {md[i60]:+.2f}")
print("플러스 사례", sum(c[i60] > 0 for c in cases), "/ 5")
m4 = mean_arr(cases[:4])
print(f"무너진 한 건을 빼면 평균 +60 {m4[i60]:+.2f}")
gap = [round(m[i] - md[i], 2) for i in range(len(T))]
first = next(t for t, g in zip(T, gap) if abs(g) > 3)
print("평균과 중앙값이 3%p 넘게 벌어지기 시작한 날 t =", first)

# 자바스크립트 덧셈은 null 을 0 으로 센다: 빈 날이 섞이면 평균이 0 쪽으로 끌린다
def js_add(s, x):
    return s + (0 if x is None else x)


holey = [[0, 2, 4], [0, None, 6], [0, 4, 8]]
s1 = sum(c[1] for c in holey if c[1] is not None) / 2
s2 = js_add(js_add(js_add(0, holey[0][1]), holey[1][1]), holey[2][1]) / 3
print(f"t=1 값: 빈칸 빼고 평균 {s1:.2f} · meanArr 식(null=0) {s2:.2f}")
