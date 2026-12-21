# ch01_pages.py - 빌더(build.py)와 확장 파일(ext*.py)을 실행하지 않고 읽어서
# 상단 메뉴의 최종 순서, 이슈 상세 쪽 수, 언어별 쪽 수, 같은 이름 함수의 덮어쓰기 순서를 다시 센다.
# 읽는 자료: AIPORT_ROOT/site2/build.py, ext.py, ext2.py ~ ext27.py (아무것도 쓰지 않는다)
import ast
import os
import re
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch01/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
SITE = Path(os.environ["AIPORT_ROOT"]) / "site2"


def text(name):
    return (SITE / name).read_text(encoding="utf8")


# 1) build.py 의 기본 화면 목록과 언어 목록
build = text("build.py")
PAGES = ast.literal_eval(re.search(r"^PAGES = (\[.*\])$", build, re.M).group(1))
LANGS = ast.literal_eval(re.search(r"^LANGS = (\[.*?\]);", build, re.M).group(1))
print("build.py 기본 화면", len(PAGES), PAGES)

# 2) 실행 순서: build.py 가 ext.py 를, ext.py 가 ext2 ~ ext27 을 차례로 exec 한다
order = ["ext.py"] + re.findall(r'os\.path\.join\(H, "(ext\d+\.py)"\)', text("ext.py"))
print("확장 파일 실행 순서", len(order), "개:", " ".join(order))

# 3) 순서대로 따라가며 PAGES 를 바꾸는 줄만 실행하고, 같은 이름 함수 정의를 모은다
names = {}
defs = {"navfix": [], "emit_analysis": [], "body": [], "control_room2": []}
for f in order:
    for no, line in enumerate(text(f).splitlines(), 1):
        if re.match(r"PAGES(\.insert\(|\[:\] = )", line):
            ns = {"PAGES": PAGES}
            exec(line, ns)                      # PAGES 를 바꾸는 한 줄만 실행
            PAGES = ns["PAGES"]
            print(f"  {f}:{no}  {line.strip()[:70]}")
        m = re.match(r"\s*def (\w+)\(", line)
        if m and m.group(1) in defs:
            defs[m.group(1)].append(f"{f}:{no}")
    for k, ko in re.findall(r'"n_(\w+)": \("([^"]+)"', text(f)):
        names[k] = ko
for k, ko in re.findall(r'"n_(\w+)": \("([^"]+)"', build):
    names.setdefault(k, ko)
for k, ko in re.findall(r'T\["n_(\w+)"\] = \("([^"]+)"', "".join(text(f) for f in order)):
    names[k] = ko

print("최종 상단 메뉴", len(PAGES), "개")
print("  " + " · ".join(names.get(p, p) for p in PAGES))

# 4) 이슈 상세 쪽 수 = TOPIC 사전의 열쇠 수(ext.py:5 의 ISSUE_PAGES)
tree = ast.parse(build)
topic = next(n.value for n in tree.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "TOPIC")
n_issue = len(topic.keys)
total = (len(PAGES) + n_issue) * len(LANGS)
print(f"이슈 상세 {n_issue}쪽, 언어 {len(LANGS)}개 {LANGS}")
print(f"manifest pages = ({len(PAGES)} + {n_issue}) x {len(LANGS)} = {total}")
print("build.py 기본 목록만 썼다면", (10 + n_issue) * len(LANGS))

# 5) 같은 이름으로 다시 정의된 함수: 마지막 정의가 이긴다(앞 정의를 변수에 잡아 두면 감싼다)
for k, v in defs.items():
    print(f"def {k}: {len(v)}번 -> " + ", ".join(v))
wraps = re.findall(r"^\s*(_\w+) = (navfix|emit_analysis)$", "\n".join(text(f) for f in order), re.M)
print("앞 정의를 잡아 두는 줄:", ", ".join(f"{a}={b}" for a, b in wraps))
