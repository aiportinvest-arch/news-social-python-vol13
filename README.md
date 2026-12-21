# 뉴스와 소셜, 세상의 움직임을 증거하라 — 파이썬 코드판 13권의 코드

지은이 Jason Lee. 책에 실린 실험 스크립트와 실행 결과를 장별로 모은 저장소입니다.

## 구성

| 폴더 | 장 | 스크립트 |
|---|---|---|
| `ch01/` | 1장 이 책이 묻는 것 | ch01_pages.py, ch01_today.py |
| `ch02/` | 2장 뉴스/소셜은 무엇을 세나 | ch02_accuracy.py, ch02_tag_score.py |
| `ch03/` | 3장 오늘의 이슈 읽기 | ch03_issue_freq.py, ch03_terminal.py |
| `ch04/` | 4장 이슈는 어떻게 번지나 | ch04_interest_defs.py, ch04_spread_curve.py |
| `ch05/` | 5장 다가오는 정책 일정 | ch05_bill_order.py, ch05_policy_calendar.py |
| `ch06/` | 6장 분위기와 국면 | ch06_regime_series.py, ch06_sentiment_recount.py |
| `ch07/` | 7장 사건 박물관 타임머신 | ch07_museum_numbers.py, ch07_path_rebuild.py, ch07_review_rule.py |
| `ch08/` | 8장 사례 비교실 | ch08_case_stats.py, ch08_mean_median_synth.py, ch08_series_rebuild.py |
| `ch09/` | 9장 과거 사건 되짚기와 사건 반응 지도 | ch09_eventback_a1.py, ch09_prefill_table.py, ch09_reactmap_a2.py |
| `ch10/` | 10장 조건으로 사건 찾기와 회복 기간 | ch10_range_sets.py, ch10_recovery_analog.py, ch10_trigger_scan.py |
| `ch11/` | 11장 이슈에서 분석 화면으로: 허브, 미리 채움, 주제 워커 | ch11_eventcard_words.py, ch11_sidebar_map.py, ch11_topic_guard.py |
| `ch12/` | 12장 금리와 채권: 곡선, 충격, 대출 한도의 코드 | ch12_curve_week.py, ch12_mortgage.py, ch12_rate_shock.py |
| `ch13/` | 13장 주식과 지수 | ch13_corr_idio.py, ch13_index_risk.py |
| `ch14/` | 14장 집 | ch14_house.py, ch14_tax.py |
| `ch15/` | 15장 원자재와 환율 | ch15_metal_energy.py, ch15_tail_fx.py |
| `ch16/` | 16장 가상자산 | ch16_cone_regime.py, ch16_risk_tail.py |
| `ch17/` | 17장 사모와 비상장: 장부 값과 주가 사이 | ch17_formpf.py, ch17_listed_dd.py |
| `ch18/` | 18장 금리 사건 | ch18_a1_rates.py, ch18_rate_paths.py |
| `ch19/` | 19장 원자재·전쟁·관세 | ch19_first_bottom.py, ch19_tariff_split.py, ch19_trigger_spx.py |
| `ch20/` | 20장 금융 불안과 환율 | ch20_a1_crisis.py, ch20_paths.py, ch20_trigger_fx.py |
| `ch21/` | 21장 가상자산 사건 | ch21_crypto_tail.py, ch21_museum_crypto.py |
| `ch22/` | 22장 부동산 정책과 사모 유동성 | ch22_house_e11.py, ch22_tax_c4.py |
| `ch23/` | 23장 기업 사건 | ch23_case_types.py, ch23_eventcard_parse.py, ch23_idio_week.py |
| `ch24/` | 24장 판단을 봉인하고 채점하기 | ch24_range_cov.py, ch24_score_browse.py, ch24_sentence_ok.py |
| `ch25/` | 25장 이 책으로 알 수 없는 것 | ch25_baseline_eval.py, ch25_source_state.py |

각 장 폴더의 `out/` 에 저자의 환경에서 실제로 돌려 얻은 출력이 있습니다.

## 실행

환경: Python 3.10 이상(저자 환경 3.13), numpy, pandas 2.2 이상. 일부 스크립트는 Node.js(저자 환경 v24)도 씁니다(`node` 가 PATH 에 있어야 함).

```
pip install -r requirements.txt
python -B ch08/ch08_mean_median_synth.py
```

- 이름에 `_synth` 가 붙은 스크립트는 다른 자료 없이 돕니다. 숫자는 스크립트가 만드는 가상 자료이거나 설명용 가정입니다.
- 나머지 스크립트는 환경변수 `AIPORT_ROOT`(사이트 소스 루트: `collectors/`, `site2/`, `analysis_data/`, `case_worker/`, `data/`, `out/` 을 가진 폴더)를 지정해야 돕니다. 이 저장소에는 사이트 소스와 수집 자료가 들어 있지 않습니다. 변수가 없으면 안내 한 줄을 찍고 종료 코드 2 로 끝납니다. 이때는 각 `out/` 의 출력을 읽으십시오.
- 스크립트는 읽는 폴더에 쓰지 않습니다. `python -B` 로 돌리십시오.
- 과거 자료로 계산한 연구·교육용 결과이며 투자 권유가 아닙니다.

## 라이선스

MIT (LICENSE)
