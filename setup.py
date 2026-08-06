#!/usr/bin/env python3
"""Bootstrap, build, and package the LaTeX resume.

This project has no Python package dependencies.  Python is used here only to
provide one portable setup command for Windows, macOS, and Linux.
"""

from __future__ import annotations

import argparse
import platform
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parent
MAIN_FILE = "main.tex"
OVERLEAF_ARCHIVE = ROOT / "dist" / "Resume-File-1-Overleaf.zip"
OVERLEAF_FILES = (
    "main.tex",
    "cv-settings.tex",
    "cv-content.tex",
    "style/cvstyle.sty",
)

# LaTeX files checked by kpsewhich and their TeX Live package names.
REQUIRED_LATEX_PACKAGES = {
    "geometry.sty": "geometry",
    "etoolbox.sty": "etoolbox",
    "xcolor.sty": "xcolor",
    "tikz.sty": "pgf",
    "enumitem.sty": "enumitem",
    "tabularx.sty": "tools",
    "array.sty": "tools",
    "hyperref.sty": "hyperref",
    "iftex.sty": "iftex",
    "ragged2e.sty": "ragged2e",
    "lmodern.sty": "lmodern",
}
OPTIONAL_LATEX_PACKAGES = {
    # The stylesheet falls back cleanly when these enhancements are absent.
    "opensans.sty": "opensans",
    "needspace.sty": "needspace",
}


class SetupError(RuntimeError):
    """A setup problem with a user-friendly message."""


def run(command: list[str], *, capture: bool = False) -> subprocess.CompletedProcess[str]:
    """Run a command from the project root and fail on errors."""
    return subprocess.run(
        command,
        cwd=ROOT,
        check=True,
        text=True,
        stdout=subprocess.PIPE if capture else None,
        stderr=subprocess.PIPE if capture else None,
    )


def tex_install_hint() -> str:
    system = platform.system()
    if system == "Windows":
        return "Install MiKTeX from https://miktex.org/download (enable automatic package installation)."
    if system == "Darwin":
        return "Install MacTeX from https://tug.org/mactex/ (BasicTeX also works with `tlmgr`)."
    return "Install TeX Live with your package manager (for example, `sudo apt install texlive-full`)."


def require_tex_tools() -> None:
    missing = [name for name in ("pdflatex", "kpsewhich") if shutil.which(name) is None]
    if missing:
        raise SetupError(
            f"Missing required command(s): {', '.join(missing)}.\n{tex_install_hint()}"
        )


def missing_latex_packages(packages: dict[str, str]) -> dict[str, str]:
    require_tex_tools()
    missing: dict[str, str] = {}
    for latex_file, package in packages.items():
        result = subprocess.run(
            ["kpsewhich", latex_file],
            cwd=ROOT,
            check=False,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
        )
        if not result.stdout.strip():
            missing[latex_file] = package
    return missing


def check() -> bool:
    """Check whether the project can be compiled on this computer."""
    required = missing_latex_packages(REQUIRED_LATEX_PACKAGES)
    optional = missing_latex_packages(OPTIONAL_LATEX_PACKAGES)
    if required:
        print("Missing required LaTeX files:")
        for latex_file, package in required.items():
            print(f"  - {latex_file} (TeX Live package: {package})")
        return False
    if optional:
        print("Optional LaTeX enhancements not installed (the CV will use its fallbacks):")
        for latex_file, package in optional.items():
            print(f"  - {latex_file} (TeX Live package: {package})")
    print("Setup check passed: pdfLaTeX and all required packages are available.")
    return True


def install() -> None:
    """Install missing packages using TeX Live or MiKTeX tooling."""
    all_packages = dict(REQUIRED_LATEX_PACKAGES)
    all_packages.update(OPTIONAL_LATEX_PACKAGES)
    missing = missing_latex_packages(all_packages)
    if not missing:
        print("All required LaTeX packages are already installed.")
        return
    required_missing = {
        latex_file: package
        for latex_file, package in missing.items()
        if latex_file in REQUIRED_LATEX_PACKAGES
    }
    packages = sorted(set(missing.values()))

    if shutil.which("tlmgr"):
        commands = [["tlmgr", "install", *packages]]
        manager = "TeX Live"
    elif shutil.which("mpm"):
        commands = [["mpm", f"--install={package}"] for package in packages]
        manager = "MiKTeX"
    elif required_missing:
        raise SetupError(
            "Required LaTeX packages are missing and no supported package manager "
            "(`tlmgr` or `mpm`) is available.\n"
            f"Install these packages with your TeX distribution: {' '.join(packages)}"
        )
    else:
        print(
            "Optional enhancements are unavailable and no supported package manager "
            "was found; continuing with the built-in fallbacks."
        )
        return

    print(f"Installing {manager} packages: {' '.join(packages)}")
    try:
        for command in commands:
            run(command)
    except subprocess.CalledProcessError as error:
        if not missing_latex_packages(REQUIRED_LATEX_PACKAGES):
            print("Optional enhancements could not be installed; continuing with fallbacks.")
            return
        raise SetupError(
            f"{manager} could not install the required packages automatically. "
            "Install the listed packages with your TeX distribution or OS package manager."
        ) from error


def build() -> None:
    """Compile twice so links and PDF metadata are finalized."""
    require_tex_tools()
    for source in OVERLEAF_FILES:
        if not (ROOT / source).is_file():
            raise SetupError(f"Required project file is missing: {source}")
    command = ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", MAIN_FILE]
    print("Building main.pdf (two pdfLaTeX passes)...")
    run(command)
    run(command)
    print(f"Created {ROOT / 'main.pdf'}")


def package_overleaf() -> None:
    """Create a source-only ZIP whose root can be uploaded directly to Overleaf."""
    for source in OVERLEAF_FILES:
        if not (ROOT / source).is_file():
            raise SetupError(f"Required Overleaf file is missing: {source}")
    OVERLEAF_ARCHIVE.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(OVERLEAF_ARCHIVE, "w", zipfile.ZIP_DEFLATED) as archive:
        for source in OVERLEAF_FILES:
            archive.write(ROOT / source, source)
    print(f"Created {OVERLEAF_ARCHIVE}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "command",
        nargs="?",
        default="setup",
        choices=("check", "install", "build", "overleaf", "setup"),
        help="operation to run (default: setup = install, build, and package)",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        if args.command == "check":
            return 0 if check() else 1
        if args.command == "install":
            install()
        elif args.command == "build":
            if not check():
                raise SetupError("Run `python setup.py install` before building.")
            build()
        elif args.command == "overleaf":
            package_overleaf()
        else:
            install()
            if not check():
                raise SetupError("Some required LaTeX packages are still missing.")
            build()
            package_overleaf()
    except (SetupError, subprocess.CalledProcessError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
