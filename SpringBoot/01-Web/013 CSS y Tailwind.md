[Índice de Spring Boot](../index.md) · [Formularios con Thymeleaf](011%20Thymeleaf%20y%20formularios.md) · [Prueba de navegador](../03-Pruebas/033%20Pruebas%20de%20extremo%20a%20extremo.md)

Thymeleaf genera el HTML que recibe el navegador. El CSS define su aspecto. Spring Boot sirve el CSS de la aplicación desde `src/main/resources/static`. Por ejemplo, `static/css/formulario.css` queda disponible en la URL `/css/formulario.css`.

```mermaid
flowchart LR
    T["Plantilla Thymeleaf"] --> H["HTML renderizado"]
    C["CSS propio o Tailwind compilado"] --> S["static/css"]
    H --> N["Navegador"]
    S --> N
```

## Opción 1. Hoja de estilos propia

Se crea `src/main/resources/static/css/formulario.css`.

```css
.formulario {
    max-width: 32rem;
    margin: 2rem auto;
    padding: 1rem;
}

.error {
    color: #9f1239;
}
```

El enlace se coloca dentro de `<head>` en `templates/form-saludo.html`. El formulario recibe la clase `formulario` y el elemento que muestra los errores recibe la clase `error`.

```html
<link rel="stylesheet" th:href="@{/css/formulario.css}">
```

## Opción 2. Tailwind CSS 4

Tailwind genera una hoja de estilos a partir de las clases que encuentra en las plantillas. Desde la raíz del proyecto, con Node.js y npm disponibles, se agregan el paquete y su herramienta de compilación. Si el repositorio ya tiene `package.json`, se utiliza ese archivo.

```shell
npm init -y
npm install -D tailwindcss@4 @tailwindcss/cli@4
```

El archivo `src/main/resources/tailwind.css` indica qué plantillas se analizan. La ruta de `@source` es relativa al archivo CSS de entrada.

```css
@import "tailwindcss" source(none);
@source "./templates";
```

El archivo de salida se genera en `static/css`. Durante la edición puede añadirse `--watch`. Para preparar el JAR, se ejecuta una compilación finita antes de `./mvnw package`.

```shell
mkdir -p src/main/resources/static/css
npx @tailwindcss/cli -i ./src/main/resources/tailwind.css -o ./src/main/resources/static/css/tailwind.css
```

En la plantilla se enlaza la hoja compilada y se aplican las clases. Los atributos `th:action`, `th:object`, `th:field` y `th:errors` mantienen el comportamiento del formulario.

```html
<link rel="stylesheet" th:href="@{/css/tailwind.css}">
<form class="mx-auto mt-8 max-w-lg space-y-3 p-4"
      method="post" th:action="@{/saludos}" th:object="${saludoForm}">
  <label for="nombre" class="block font-semibold">Nombre</label>
  <input id="nombre" th:field="*{nombre}" class="block w-full rounded border p-2">
  <p th:errors="*{nombre}" class="text-rose-800"></p>
  <button class="rounded bg-blue-700 px-4 py-2 text-white" type="submit">Enviar</button>
</form>
```

Las clases deben aparecer completas en las plantillas para que Tailwind las detecte. Si el formulario se ve sin estilos, se comprueba en el navegador que `/css/tailwind.css` devuelve `200` y que la hoja incluye las clases de la plantilla.
