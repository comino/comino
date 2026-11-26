import xml.dom.minidom

import build


def test_svgs_are_valid_and_complete():
    for theme in build.THEMES:
        doc = xml.dom.minidom.parse(f"{theme}_mode.svg")
        text = "".join(n.data for n in doc.getElementsByTagName("tspan") for n in n.childNodes)
        for item in build.INFO:
            if isinstance(item, tuple):
                assert item[0] in text and item[1] in text


def test_info_lines_have_equal_width():
    for line in build.info_lines(build.THEMES["dark"]):
        width = sum(len(t) for t, _ in line)
        assert width == build.INFO_W or width == 1, line


def test_art_fits_box():
    art = build.ascii_art("portrait.png", True)
    assert len(art) == build.ART_H
    assert all(len(l) <= build.ART_W for l in art)
    assert sum(c != " " for l in art for c in l) > build.ART_W * build.ART_H / 3


def test_no_thesis():
    for theme in build.THEMES:
        assert "thesis" not in open(f"{theme}_mode.svg").read().lower()
