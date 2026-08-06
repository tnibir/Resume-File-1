# Resume File 1

A clean, editable, and portable Overleaf/LaTeX CV for Tasbiul Islam Nibir.

## Design

- Open Sans throughout, with an automatic Latin Modern Sans fallback
- Open Sans Light for the name
- Open Sans Semibold for restrained hierarchy
- Open Sans Regular for body text
- aligned left labels and right content
- compact gold section rules with short yellow bars
- equal top, left, right and bottom page margins
- interpersonal and technical skills placed only at the end
- selectable text and Unicode mapping for ATS/PDF extraction

## Edit the CV

Personal details and all design settings:

```text
cv-settings.tex
```

All CV content:

```text
cv-content.tex
```

Each section is left aligned by default. To override one section, pass `left`,
`justify`, `center`, or `right` as its optional alignment value:

```tex
\begin{CVSection}[justify]{Professional Summary}
...
\end{CVSection}
```

The professional summary uses the `\CVProfessionalSummaryAlignment` setting,
which is set to `justify` in `cv-settings.tex`.

Layout implementation (normally does not need editing):

```text
style/cvstyle.sty
```

## Set up on another computer

Install Python 3 and a TeX distribution first:

- Windows: [MiKTeX](https://miktex.org/download) with automatic package installation enabled
- macOS: [MacTeX](https://tug.org/mactex/) or BasicTeX
- Linux: TeX Live (for example, `sudo apt install texlive-full` on Ubuntu/Debian)

Then run the portable setup script from this folder:

```bash
python setup.py
```

It checks and installs missing packages using TeX Live (`tlmgr`) or MiKTeX
(`mpm`) when available, builds `main.pdf`, and creates
`dist/Resume-File-1-Overleaf.zip`. Optional font enhancements never prevent a
build; the stylesheet has portable fallbacks.

Individual commands are also available:

```bash
python setup.py check
python setup.py install
python setup.py build
python setup.py overleaf
```

The script itself uses only the Python standard library, so no `pip install` is
needed.

## Quick build on macOS/Linux

```bash
cd "CV Format"
chmod +x build.sh
./build.sh --open
```

For later rebuilds:

```bash
./build.sh --open
```

The output is `main.pdf`.

## Use in Overleaf

1. Run `python setup.py overleaf`.
2. In Overleaf, choose **New Project > Upload Project** and upload
   `dist/Resume-File-1-Overleaf.zip`.
3. If Overleaf asks, set `main.tex` as the main document.
4. Select **pdfLaTeX** and recompile.

Open Sans is used when installed; otherwise the project falls back automatically
to Latin Modern Sans.
