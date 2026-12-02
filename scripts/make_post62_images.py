# -*- coding: utf-8 -*-
"""post-62 (2026년 11월 청약 결산) 이미지 5장 생성.

수치는 /tools/bunyang-alarm/data.json (2026-12-01 12:48 갱신)을 접수시작일(RCEPT_BGNDE)
기준으로 직접 집계한 확정값만 사용한다. 실행 시 data.json과 교차검증(verify)한다.

저장: blog/images/post-62/{hero,area,top5,seoul,dec}.png  (각 1200x675, 흰 배경)
"""
import json
import os
import sys
from datetime import date

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "blog", "images", "post-62")
DATA = os.path.join(ROOT, "tools", "bunyang-alarm", "data.json")
os.makedirs(OUT, exist_ok=True)

# ---------- 폰트 ----------
FONT_CANDIDATES = [
    r"C:\Windows\Fonts\malgun.ttf",
    r"C:\Windows\Fonts\malgunbd.ttf",
    "/System/Library/Fonts/AppleSDGothicNeo.ttc",
    "/usr/share/fonts/truetype/nanum/NanumGothic.ttf",
]
for p in FONT_CANDIDATES:
    if os.path.exists(p):
        font_manager.fontManager.addfont(p)
available = {f.name for f in font_manager.fontManager.ttflist}
for name in ("Malgun Gothic", "AppleGothic", "NanumGothic", "Noto Sans CJK KR"):
    if name in available:
        plt.rcParams["font.family"] = name
        FONT_NAME = name
        break
else:
    print("한글 폰트를 찾지 못했습니다.", file=sys.stderr)
    sys.exit(1)
plt.rcParams["axes.unicode_minus"] = False

# ---------- 색 ----------
TEAL = "#0d9488"
TEAL_DARK = "#0f766e"
TEAL_LIGHT = "#99f6e4"
ORANGE = "#f97316"
GRAY = "#94a3b8"
INK = "#0f172a"
SUB = "#475569"

FIGSIZE = (12, 6.75)  # 1200x675 @ dpi=100
DPI = 100
SRC = "자료: 청약홈 분양정보(한국부동산원) · 접수시작일 기준 · 2026-12-01 12:48 집계"

# ---------- 확정 수치 ----------
MONTHS = ["9월", "10월", "11월"]
COUNTS = [31, 24, 46]
HOUSEHOLDS = [15401, 13507, 18360]

AREA = [
    ("경기", 23), ("전북", 4), ("부산", 3), ("경북", 3), ("서울", 3), ("인천", 3),
    ("충남", 2), ("제주", 2), ("전남", 1), ("울산", 1), ("강원", 1),
]

TOP5 = [  # (줄인 이름, 지역, 세대수, 접수)
    ("향남 롯데캐슬\n시그니처", "경기", 1542, "11/02~04"),
    ("구미 파크원\n데시앙", "경북", 1355, "11/23~25"),
    ("포레나\n지제역", "경기", 1098, "11/09~11"),
    ("더샵\n천안라크원", "충남", 1032, "11/30~12/02"),
    ("아르뮤제\n자이", "경기", 984, "11/23~25"),
]

SEOUL = [  # (단지, 세대수, 시작, 끝)
    ("중화역 라온프라이빗 센트로", 113, date(2026, 11, 16), date(2026, 11, 19)),
    ("해링턴 플레이스 문래", 218, date(2026, 11, 23), date(2026, 11, 26)),
    ("경희궁 에피트", 134, date(2026, 11, 25), date(2026, 11, 30)),
]

DEC = [  # 12월 접수 예정 11곳 중 세대수 상위 4 (data.json의 12월 항목)
    ("일광 THE S", "부산", 1968, "12/07~09"),
    ("경북도청 푸르지오\n퍼스티온", "경북", 1165, "12/07~09"),
    ("세종스마트시티\n엘 수자인 L6", "세종", 818, "12/07~09"),
    ("트리븐 가흥", "경북", 765, "12/02~04"),
]


# ---------- 교차검증 ----------
def verify():
    if not os.path.exists(DATA):
        print("[verify] data.json 없음 - 건너뜀")
        return
    d = json.load(open(DATA, encoding="utf-8"))
    items = d["items"]

    def by(prefix):
        return [x for x in items if (x.get("RCEPT_BGNDE") or "").startswith(prefix)]

    def hh(a):
        return sum(int(x.get("TOT_SUPLY_HSHLDCO") or 0) for x in a)

    for m, c, h in zip(("2026-09", "2026-10", "2026-11"), COUNTS, HOUSEHOLDS):
        a = by(m)
        assert (len(a), hh(a)) == (c, h), f"{m}: {len(a)}/{hh(a)} != {c}/{h}"
    nov = by("2026-11")
    cnt = {}
    for x in nov:
        cnt[x["SUBSCRPT_AREA_CODE_NM"]] = cnt.get(x["SUBSCRPT_AREA_CODE_NM"], 0) + 1
    assert cnt == dict(AREA), f"area mismatch {cnt}"
    top = sorted(nov, key=lambda x: -int(x["TOT_SUPLY_HSHLDCO"]))[:5]
    assert [int(x["TOT_SUPLY_HSHLDCO"]) for x in top] == [t[2] for t in TOP5]
    seoul = {x["HOUSE_NM"]: x for x in nov if x["SUBSCRPT_AREA_CODE_NM"] == "서울"}
    for name, h, s, e in SEOUL:
        x = seoul[name]
        assert int(x["TOT_SUPLY_HSHLDCO"]) == h
        assert x["RCEPT_BGNDE"] == s.isoformat() and x["RCEPT_ENDDE"] == e.isoformat()
    dec = sorted(by("2026-12"), key=lambda x: -int(x["TOT_SUPLY_HSHLDCO"]))
    assert len(dec) == 11, f"12월 {len(dec)}곳"
    assert [int(x["TOT_SUPLY_HSHLDCO"]) for x in dec[:4]] == [t[2] for t in DEC]
    print(f"[verify] OK  updatedAt={d['updatedAt']}  items={d['count']}")


# ---------- 공통 ----------
def base(title, subtitle=None):
    fig = plt.figure(figsize=FIGSIZE, dpi=DPI, facecolor="white")
    fig.text(0.05, 0.935, title, fontsize=24, fontweight="bold", color=INK, ha="left", va="center")
    if subtitle:
        fig.text(0.05, 0.875, subtitle, fontsize=13.5, color=SUB, ha="left", va="center")
    fig.text(0.05, 0.03, SRC, fontsize=11, color=GRAY, ha="left", va="center")
    return fig


def clean(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#cbd5e1")
    ax.tick_params(colors=SUB, labelsize=12)
    ax.set_facecolor("white")


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=DPI, facecolor="white")  # tight 금지: 1200x675 유지
    plt.close(fig)
    print(f"saved {name}  {os.path.getsize(path):,} bytes")


# ---------- 1) hero ----------
def hero():
    fig = base("월별 청약 접수 추이 (2026년 9~11월)",
               "막대: 접수 시작 단지 수(곳) · 선: 공급 세대수(세대)")
    ax = fig.add_axes([0.09, 0.15, 0.80, 0.66])
    clean(ax)
    colors = [GRAY, GRAY, TEAL]
    bars = ax.bar(MONTHS, COUNTS, color=colors, width=0.5, zorder=2)
    ax.set_ylim(0, 60)
    ax.set_ylabel("접수 단지 수 (곳)", fontsize=13, color=SUB)
    ax.set_xlabel("접수시작일 기준 월", fontsize=13, color=SUB)
    ax.grid(axis="y", color="#e2e8f0", zorder=0)
    for b, v in zip(bars, COUNTS):
        ax.text(b.get_x() + b.get_width() / 2, v / 2, f"{v}곳", ha="center", va="center",
                fontsize=19, fontweight="bold", color="white", zorder=3)
    ax2 = ax.twinx()
    ax2.spines["top"].set_visible(False)
    ax2.spines["left"].set_visible(False)
    ax2.spines["right"].set_color("#cbd5e1")
    ax2.tick_params(colors=SUB, labelsize=12)
    ax2.plot(MONTHS, HOUSEHOLDS, color=ORANGE, marker="o", markersize=10, linewidth=3, zorder=4)
    ax2.set_ylim(0, 24000)
    ax2.set_ylabel("공급 세대수 (세대)", fontsize=13, color=SUB, labelpad=16)
    ax2.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{int(v):,}"))
    for m, h in zip(MONTHS, HOUSEHOLDS):
        ax2.annotate(f"{h:,}세대", (m, h), textcoords="offset points", xytext=(0, 14),
                     ha="center", fontsize=14, fontweight="bold", color=ORANGE)
    save(fig, "hero.png")


# ---------- 2) area ----------
def area():
    fig = base("지역별 접수 단지 수", "2026년 11월 접수 46곳 · 경기 23곳으로 가장 많음")
    ax = fig.add_axes([0.11, 0.15, 0.82, 0.66])
    clean(ax)
    names = [a[0] for a in AREA][::-1]
    vals = [a[1] for a in AREA][::-1]
    cols = [ORANGE if n == "경기" else TEAL for n in names]
    bars = ax.barh(names, vals, color=cols, height=0.62, zorder=2)
    ax.set_xlim(0, 27)
    ax.set_xlabel("접수 단지 수 (곳)", fontsize=13, color=SUB)
    ax.set_ylabel("지역", fontsize=13, color=SUB, labelpad=14)
    ax.grid(axis="x", color="#e2e8f0", zorder=0)
    ax.tick_params(axis="y", labelsize=13)
    for b, v in zip(bars, vals):
        ax.text(v + 0.35, b.get_y() + b.get_height() / 2, f"{v}곳", va="center",
                fontsize=13, fontweight="bold", color=INK)
    save(fig, "area.png")


# ---------- 3) top5 ----------
def top5():
    fig = base("세대수 상위 5개 단지", "2026년 11월 접수 · 막대 아래: 지역 · 접수 기간")
    ax = fig.add_axes([0.09, 0.28, 0.88, 0.53])
    clean(ax)
    xs = range(len(TOP5))
    vals = [t[2] for t in TOP5]
    bars = ax.bar(xs, vals, color=TEAL, width=0.55, zorder=2)
    ax.set_ylim(0, 1900)
    ax.set_ylabel("공급 세대수 (세대)", fontsize=13, color=SUB)
    ax.set_xlabel("단지 (이름 줄임)", fontsize=13, color=SUB, labelpad=14)
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{int(v):,}"))
    ax.grid(axis="y", color="#e2e8f0", zorder=0)
    ax.set_xticks(list(xs))
    ax.set_xticklabels([f"{t[0]}\n{t[1]} · {t[3]}" for t in TOP5], fontsize=11.5, color=INK)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 30, f"{v:,}", ha="center", va="bottom",
                fontsize=15, fontweight="bold", color=INK)
    save(fig, "top5.png")


# ---------- 4) seoul ----------
def seoul():
    fig = base("서울 접수 일정 3건", "2026년 11월 접수 · 막대 길이 = 접수 기간(11/16~12/02 축)")
    ax = fig.add_axes([0.30, 0.17, 0.66, 0.60])
    clean(ax)
    d0 = date(2026, 11, 16)
    n = (date(2026, 12, 2) - d0).days + 1  # 17일
    rows = SEOUL[::-1]
    for i, (name, h, s, e) in enumerate(rows):
        start = (s - d0).days
        length = (e - s).days + 1
        ax.barh(i, length, left=start, height=0.5, color=TEAL, zorder=2)
        ax.text(start + length / 2, i, f"{s.month}/{s.day:02d}~{e.month}/{e.day:02d}",
                ha="center", va="center", fontsize=12.5, fontweight="bold", color="white", zorder=3)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([f"{r[0]}\n({r[1]}세대)" for r in rows], fontsize=12.5, color=INK)
    ax.set_xlim(0, n)
    ticks = [0, 7, 14, 16]
    labels = []
    for t in ticks:
        dd = date.fromordinal(d0.toordinal() + t)
        labels.append(f"{dd.month}/{dd.day:02d}")
    ax.set_xticks(ticks)
    ax.set_xticklabels(labels, fontsize=12)
    ax.set_xticks(range(n), minor=True)
    ax.set_xlabel("접수 날짜 (2026년, 월/일)", fontsize=13, color=SUB)
    ax.set_ylabel("단지 (공급 세대수)", fontsize=13, color=SUB, labelpad=14)
    ax.grid(axis="x", which="both", color="#e2e8f0", zorder=0)
    ax.set_axisbelow(True)
    save(fig, "seoul.png")


# ---------- 5) dec ----------
def dec():
    fig = base("12월 접수 예정 (세대수 상위)", "12월 접수 예정 11곳 중 세대수 상위 4곳 · 막대 아래: 지역 · 접수 기간")
    ax = fig.add_axes([0.09, 0.28, 0.88, 0.53])
    clean(ax)
    xs = range(len(DEC))
    vals = [t[2] for t in DEC]
    bars = ax.bar(xs, vals, color=[ORANGE] + [TEAL] * 3, width=0.55, zorder=2)
    ax.set_ylim(0, 2400)
    ax.set_ylabel("공급 세대수 (세대)", fontsize=13, color=SUB)
    ax.set_xlabel("단지 (이름 줄임)", fontsize=13, color=SUB, labelpad=14)
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{int(v):,}"))
    ax.grid(axis="y", color="#e2e8f0", zorder=0)
    ax.set_xticks(list(xs))
    ax.set_xticklabels([f"{t[0]}\n{t[1]} · {t[3]}" for t in DEC], fontsize=11.5, color=INK)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 36, f"{v:,}", ha="center", va="bottom",
                fontsize=15, fontweight="bold", color=INK)
    save(fig, "dec.png")


if __name__ == "__main__":
    print("font:", FONT_NAME)
    verify()
    hero()
    area()
    top5()
    seoul()
    dec()
