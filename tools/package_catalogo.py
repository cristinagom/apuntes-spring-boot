#!/usr/bin/env python3
"""Prepara la descarga del código del catálogo para los apuntes."""

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


WORKSPACE = Path(__file__).resolve().parents[2]
PROJECT = WORKSPACE / "catalogo-productos"
DOWNLOAD = WORKSPACE / "SpringBoot" / "recursos" / "catalogo-productos.zip"
PROJECT_FILES = (
    ".dockerignore", ".gitignore", ".mvn/wrapper/maven-wrapper.properties",
    "Dockerfile", "README.md", "catalogo/pom.xml", "compose.yaml", "mongodb/pom.xml",
    "mvnw", "mvnw.cmd", "package-lock.json", "package.json", "playwright.config.js", "pom.xml",
)
SOURCE_FOLDERS = ("catalogo/src", "mongodb/src", "mongodb/ejercicios", "e2e")
SOURCE_TYPES = {".css", ".graphqls", ".html", ".java", ".js", ".sql", ".yaml"}
GENERATED_CSS = Path("catalogo/src/main/resources/static/css/tailwind.css")


if __name__ == "__main__":
    files = [PROJECT / path for path in PROJECT_FILES]
    for folder in SOURCE_FOLDERS:
        for path in sorted((PROJECT / folder).rglob("*")):
            relative = path.relative_to(PROJECT)
            if (path.is_file() and path.suffix in SOURCE_TYPES
                    and relative != GENERATED_CSS
                    and not any(part.startswith(".") for part in relative.parts)):
                files.append(path)

    DOWNLOAD.parent.mkdir(parents=True, exist_ok=True)
    temporary = DOWNLOAD.with_suffix(".tmp")
    try:
        with ZipFile(temporary, "w", compression=ZIP_DEFLATED) as archive:
            for path in files:
                if not path.is_file() or path.resolve() != path:
                    raise ValueError(f"No se puede empaquetar este archivo: {path}")
                archive.write(path, Path(PROJECT.name) / path.relative_to(PROJECT))
        temporary.replace(DOWNLOAD)
    finally:
        temporary.unlink(missing_ok=True)
    print(f"{len(files)} archivos empaquetados en {DOWNLOAD.name}.")
