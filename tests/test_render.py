#!/usr/bin/env python3
"""Smoke test: every template compiles, and a broken file reports LaTeX errors.

Run with: python3 tests/test_render.py  (needs pdflatex and pdftoppm)
"""
import pathlib
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "scientific-schematics"
RENDER = SKILL / "scripts" / "render_tikz.py"


def render(tex):
    return subprocess.run([sys.executable, str(RENDER), str(tex), "--dpi", "72"],
                          capture_output=True, text=True)


def main():
    templates = sorted((SKILL / "templates").glob("*.tex"))
    assert templates, "no templates found"
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        for t in templates:
            tex = tmp / t.name
            shutil.copy(t, tex)
            r = render(tex)
            assert r.returncode == 0, f"{t.name} failed:\n{r.stdout}{r.stderr}"
            for ext in (".pdf", ".png"):
                out = tex.with_suffix(ext)
                assert out.stat().st_size > 0, f"{out.name} is empty"
            print(f"ok   {t.name}")

        bad = tmp / "broken.tex"
        bad.write_text("\\documentclass{standalone}\\begin{document}\\undefinedmacro\\end{document}\n")
        r = render(bad)
        assert r.returncode == 1 and "LaTeX failed" in r.stdout, r.stdout
        assert "Undefined control sequence" in r.stdout, r.stdout
        print("ok   broken.tex reports its error")


if __name__ == "__main__":
    main()
