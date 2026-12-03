#!/usr/bin/env python3
"""Compile a standalone TikZ .tex to PDF and a 300 DPI PNG preview.

Usage: render_tikz.py figures/name.tex [--dpi 300]
Prints the PDF and PNG paths. On failure, prints the relevant LaTeX errors.
"""
import argparse
import pathlib
import re
import subprocess
import sys
import tempfile
import shutil


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tex")
    ap.add_argument("--dpi", type=int, default=300)
    a = ap.parse_args()

    tex = pathlib.Path(a.tex).resolve()
    if not tex.exists():
        sys.exit(f"not found: {tex}")
    out_dir = tex.parent
    with tempfile.TemporaryDirectory() as tmp:
        r = subprocess.run(
            ["pdflatex", "-interaction=nonstopmode", "-halt-on-error",
             f"-output-directory={tmp}", str(tex)],
            cwd=out_dir, capture_output=True, text=True,
        )
        pdf_tmp = pathlib.Path(tmp) / (tex.stem + ".pdf")
        if r.returncode != 0 or not pdf_tmp.exists():
            log = r.stdout
            errs = [m.group(0) for m in re.finditer(r"^!.*(?:\n.*){0,3}", log, re.M)]
            print("LaTeX failed:\n" + ("\n---\n".join(errs) or log[-3000:]))
            sys.exit(1)
        pdf = out_dir / (tex.stem + ".pdf")
        shutil.copy(pdf_tmp, pdf)

    png_base = out_dir / tex.stem
    subprocess.run(["pdftoppm", "-png", "-r", str(a.dpi), "-singlefile",
                    str(pdf), str(png_base)], check=True)
    print(f"PDF: {pdf}\nPNG: {png_base}.png")


if __name__ == "__main__":
    main()
