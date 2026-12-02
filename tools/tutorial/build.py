import pathlib as _pl
HERE = _pl.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import common, home, chapters, tutsite, ch_api, ch_web, ch_ext
from course import neighbors

OUT = pathlib.Path(__file__).parent / "site"; OUT.mkdir(exist_ok=True)
REPO = ROOT / "docs" / "tutorial"
REPO.mkdir(parents=True, exist_ok=True)

CHAPTERS = {
    0: (chapters.CH0_GOAL, chapters.CH0), 1: (chapters.CH1_GOAL, chapters.CH1), 2: (chapters.CH2_GOAL, chapters.CH2),
    3: (ch_api.CH3_GOAL, ch_api.CH3), 4: (ch_api.CH4_GOAL, ch_api.CH4), 5: (ch_web.CH5_GOAL, ch_web.CH5),
    6: (ch_web.CH6_GOAL, ch_web.CH6), 7: (ch_api.CH7_GOAL, ch_api.CH7), 8: (ch_web.CH8_GOAL, ch_web.CH8),
    9: (ch_api.CH9_GOAL, ch_api.CH9), 10: (ch_web.CH10_GOAL, ch_web.CH10), 11: (ch_api.CH11_GOAL, ch_api.CH11),
    12: (ch_api.CH12_GOAL, ch_api.CH12), 13: (ch_web.CH13_GOAL, ch_web.CH13), 14: (ch_web.CH14_GOAL, ch_web.CH14),
    15: (ch_api.CH15_GOAL, ch_api.CH15), 16: (ch_web.CH16_GOAL, ch_web.CH16), 17: (ch_api.CH17_GOAL, ch_api.CH17),
    18: (ch_web.CH18_GOAL, ch_web.CH18), 19: (ch_api.CH19_GOAL, ch_api.CH19),
    20: (ch_ext.CH20_GOAL, ch_ext.CH20), 21: (ch_ext.CH21_GOAL, ch_ext.CH21),
}

pages = {}
for no, (goal, steps) in CHAPTERS.items():
    ch, prev_ch, next_ch = neighbors(no)
    body, toc = chapters.build(steps)
    home.N_STEPS[no] = len(steps)
    pages[ch["file"]] = tutsite.chapter_page(ch, body, toc, goal, prev_ch, next_ch, f"第 {no} 章 {ch['title']}")
pages["index.html"] = home.build()

for old in REPO.glob("*.html"):
    old.unlink()
for name, frag in pages.items():
    (OUT / name).write_text(frag, encoding="utf-8")
    (OUT / ("full-" + name)).write_text(common.standalone(frag), encoding="utf-8")
    (REPO / name).write_text(common.standalone(frag), encoding="utf-8")
    print(f"{name:42s} {len(frag)//1024:5d} KB")
