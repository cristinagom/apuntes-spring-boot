#!/usr/bin/env python3
"""Copia las notas y los recursos publicados de la bóveda a la web."""

import re
import shutil
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
VAULT = ROOT.parent / "SpringBoot"
DOCS = ROOT / "SpringBoot"
CHAPTER = re.compile(r"[0-9]{2}-.+")


def published_files():
    index = (VAULT / "INDICE.md").read_text(encoding="utf-8")
    intro, separator, after_intro = index.partition("\n## Abrir en Obsidian\n")
    if separator:
        index = intro.rstrip("\n") + "\n"
        next_heading = re.search(r"^## ", after_intro, re.MULTILINE)
        if next_heading:
            index += "\n" + after_intro[next_heading.start():]
    files = {Path("index.md"): index.replace("/INDICE.md", "/index.md").encode("utf-8")}

    for folder in sorted(VAULT.iterdir()):
        if folder.is_symlink() or not folder.is_dir():
            continue
        if CHAPTER.fullmatch(folder.name):
            notes = sorted(folder.glob("[0-9][0-9][0-9] *.md"))
            notes.append(folder / "INDICE.md")
            for note in notes:
                if note.is_symlink() or not note.is_file():
                    continue
                content = note.read_text(encoding="utf-8")
                content = content.replace("/INDICE.md", "/index.md")
                relative_path = note.relative_to(VAULT)
                if note.name == "INDICE.md":
                    relative_path = relative_path.with_name("index.md")
                files[relative_path] = content.encode("utf-8")
        if folder.name == "recursos":
            for resource in sorted(folder.glob("*.svg")):
                if resource.is_file() and not resource.is_symlink():
                    files[resource.relative_to(VAULT)] = resource.read_bytes()

    if not any(path.parent != Path(".") and path.suffix == ".md" for path in files):
        raise SystemExit("No se han encontrado notas numeradas en la bóveda.")
    return files


if __name__ == "__main__":
    files = published_files()
    if DOCS.exists():
        shutil.rmtree(DOCS)
    for relative_path, content in files.items():
        destination = DOCS / relative_path
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(content)
    print(f"{len(files)} archivos preparados para MkDocs.")
