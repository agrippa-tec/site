#!/usr/bin/env python3
"""Validador determinístico de higiene, links locais, IDs de loja e jornadas PT/EN/ES do site."""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

EXPECTED_PLAY_URL = "https://play.google.com/store/apps/details?id=com.agrippatec.strabo"
EXPECTED_IOS_URL = "https://apps.apple.com/app/id6817360791"

STORE_PAGES = (
    "strabo/index.html",
    "en/strabo/index.html",
    "es/strabo/index.html",
    "e/index.html",
    "teste/index.html",
)

# Jornada obrigatória por idioma: home -> pagina Strabo -> lojas oficiais
LANGUAGE_JOURNEYS = (
    ("PT", "index.html", "/strabo/", "strabo/index.html", ("/en/", "/es/")),
    ("EN", "en/index.html", "/en/strabo/", "en/strabo/index.html", ("/", "/es/")),
    ("ES", "es/index.html", "/es/strabo/", "es/strabo/index.html", ("/", "/en/")),
)

REF_RX = re.compile(r'''(?:src|href)=["']([^"'#?]+)["']''')
HREF_FULL_RX = re.compile(r'''href=["']([^"']+)["']''')


def list_site_files(root: Path, tracked_files: list[str] | None = None) -> list[str]:
    if tracked_files is not None:
        return tracked_files
    try:
        out = subprocess.check_output(["git", "-C", str(root), "ls-files"], text=True)
        files = [line.strip() for line in out.splitlines() if line.strip()]
        if files:
            return files
    except (subprocess.SubprocessError, FileNotFoundError):
        pass
    return [
        p.relative_to(root).as_posix()
        for p in sorted(root.rglob("*"))
        if p.is_file() and ".git" not in p.parts
    ]


def validate_site(
    root: Path,
    tracked_files: list[str] | None = None,
    html_overrides: dict[str, str] | None = None,
) -> tuple[list[str], int]:
    errors: list[str] = []
    tracked = list_site_files(root, tracked_files)
    overrides = html_overrides or {}

    def read_html(rel: str) -> str:
        if rel in overrides:
            return overrides[rel]
        return (root / rel).read_text(encoding="utf-8", errors="ignore")

    for rel in tracked:
        if rel.startswith("_tmp-") or "/_tmp-" in rel:
            errors.append(f"ERROR: temporário rastreado: {rel}")
        if rel.lower().endswith((".jks", ".p8", ".p12", ".env")):
            errors.append(f"ERROR: arquivo sensível: {rel}")

    html_files = [rel for rel in tracked if rel.endswith(".html")]
    html_contents: dict[str, str] = {}

    for rel in html_files:
        p = root / rel
        if rel not in overrides and not p.is_file():
            errors.append(f"ERROR: página rastreada ausente em disco: {rel}")
            continue
        text = read_html(rel)
        html_contents[rel] = text

        for target in REF_RX.findall(text):
            if target.startswith(("http://", "https://", "mailto:", "tel:", "data:", "javascript:")):
                continue
            resolved = (root / target.lstrip("/") if target.startswith("/") else (p.parent / target)).resolve()
            if not (resolved.exists() or (resolved / "index.html").exists()):
                errors.append(f"ERROR: {rel} referência quebrada: {target}")

        for href in HREF_FULL_RX.findall(text):
            if "play.google.com" in href and href != EXPECTED_PLAY_URL:
                errors.append(
                    f"ERROR: {rel} link Google Play divergente: {href!r} (esperado {EXPECTED_PLAY_URL!r})"
                )
            if "apps.apple.com" in href and href != EXPECTED_IOS_URL:
                errors.append(
                    f"ERROR: {rel} link App Store divergente: {href!r} (esperado {EXPECTED_IOS_URL!r})"
                )

    for page in STORE_PAGES:
        text = html_contents.get(page)
        if text is None:
            errors.append(f"ERROR: página de loja obrigatória ausente: {page}")
            continue
        hrefs = set(HREF_FULL_RX.findall(text))
        if EXPECTED_PLAY_URL not in hrefs:
            errors.append(f"ERROR: {page} sem link oficial da Google Play ({EXPECTED_PLAY_URL})")
        if EXPECTED_IOS_URL not in hrefs:
            errors.append(f"ERROR: {page} sem link oficial da App Store ({EXPECTED_IOS_URL})")

    for lang, home_rel, strabo_href, strabo_rel, lang_links in LANGUAGE_JOURNEYS:
        home_text = html_contents.get(home_rel)
        if home_text is None:
            errors.append(f"ERROR: jornada {lang} — home ausente: {home_rel}")
            continue
        home_hrefs = set(HREF_FULL_RX.findall(home_text))
        if strabo_href not in home_hrefs:
            errors.append(
                f"ERROR: jornada {lang} — {home_rel} sem link para página do Strabo ({strabo_href})"
            )
        for alt in lang_links:
            if alt not in home_hrefs:
                errors.append(
                    f"ERROR: jornada {lang} — {home_rel} sem seletor de idioma para {alt}"
                )
        strabo_text = html_contents.get(strabo_rel)
        if strabo_text is None:
            errors.append(f"ERROR: jornada {lang} — página de produto ausente: {strabo_rel}")
            continue
        strabo_hrefs = set(HREF_FULL_RX.findall(strabo_text))
        if EXPECTED_PLAY_URL not in strabo_hrefs or EXPECTED_IOS_URL not in strabo_hrefs:
            errors.append(
                f"ERROR: jornada {lang} — {strabo_rel} não fecha caminho até Google Play e App Store"
            )

    return errors, len(html_files)


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    root = Path(args[0]) if args else Path.cwd()
    errors, html_count = validate_site(root)

    for err in errors[:40]:
        print(err)
    if len(errors) > 40:
        print(f"... e mais {len(errors) - 40} erro(s) omitido(s).")

    if errors:
        print(f"FAIL: {len(errors)} erro(s) na validação do site.")
        return 1

    print(
        f"OK: site validado ({html_count} páginas HTML, IDs de loja conferidos e "
        "jornadas PT/EN/ES íntegras)."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
