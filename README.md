# Apuntes de Spring Boot

[Consultar los apuntes](https://cristinagom.github.io/apuntes-spring-boot/)

La web reúne los apuntes de Spring Boot de Acceso a Datos para 2.º de DAM. Se puede explorar el temario desde el menú lateral o usar el buscador.

## Mantener la publicación

Las notas se editan en la bóveda `SpringBoot` de Obsidian, situada al lado de este repositorio. La carpeta `SpringBoot/` interna es una copia para la web que se sustituye al sincronizar. El script copia el índice, las notas numeradas, las ilustraciones SVG y la descarga del catálogo de `recursos`.

Desde la raíz del repositorio, se prepara una vez el entorno de MkDocs.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Después de editar en Obsidian, se actualiza la copia y se comprueba la compilación. Si se añade o renombra una nota, también se actualiza la navegación en `mkdocs.yml`.

Si cambia el código del catálogo, antes de sincronizar se ejecuta `python3 tools/package_catalogo.py` con la carpeta `catalogo-productos` al lado del repositorio. El script actualiza el ZIP descargable de la bóveda.

```sh
python3 tools/sync_notes.py
.venv/bin/python -m mkdocs build --strict
```

Para previsualizar, se puede ejecutar `.venv/bin/python -m mkdocs serve` y abrir `http://127.0.0.1:8000/`.

Para actualizar la web pública, se sube la copia a `main` y se publica la compilación en `gh-pages`, la rama configurada en GitHub Pages.

```sh
git add SpringBoot mkdocs.yml
git commit -m "Actualiza los apuntes"
git push origin main
.venv/bin/python -m mkdocs gh-deploy --strict
```
