[Índice de Spring Boot](../index.md) · [Anterior: pruebas de integración](032%20Pruebas%20de%20integraci%C3%B3n.md)

Una prueba **end-to-end** (E2E) recorre la aplicación desde el punto de vista de quien la usa. Para el [formulario de saludo](../01-Web/011%20Thymeleaf%20y%20formularios.md), el navegador abre una página, escribe el nombre, envía el formulario y comprueba la respuesta renderizada. Se ejercitan el servidor, MVC, el servicio y las plantillas reales. Esta versión del saludo funciona sin una base de datos.

```mermaid
flowchart LR
    P["Playwright"] --> N["Navegador"]
    N --> F["Formulario Thymeleaf"]
    F --> S["Spring Boot y servicio"]
    S --> V["Página de resultado"]
    V --> N
```

## Preparar el navegador

Desde la raíz del proyecto, con Node.js disponible, se añade Playwright. Si el proyecto ya tiene `package.json` por la práctica de Tailwind, se omite `npm init -y`.

```shell
npm init -y
npm install -D @playwright/test
npx playwright install chromium
```

Para esta práctica se arranca Spring Boot desde el IDE o en otra terminal con `./mvnw spring-boot:run`. El formulario debe estar accesible en `http://localhost:8080/saludos/nuevo`. Si se usa otro puerto, se ajusta la dirección de la prueba.

## Escribir el recorrido

El archivo `e2e/saludo.spec.ts` contiene un recorrido válido y otro con un error de formulario. Los elementos se localizan por la etiqueta o el texto visible para que la prueba siga la interfaz.

```typescript
import { expect, test } from '@playwright/test';

const formulario = 'http://localhost:8080/saludos/nuevo';

test('muestra el saludo después de enviar el nombre', async ({ page }) => {
  await page.goto(formulario);
  await page.getByLabel('Nombre').fill('Leia');
  await page.getByRole('button', { name: 'Enviar' }).click();
  await expect(page.getByRole('heading', { name: 'Hola, Leia' })).toBeVisible();
});

test('muestra el error al enviar el nombre vacío', async ({ page }) => {
  await page.goto(formulario);
  await page.getByRole('button', { name: 'Enviar' }).click();
  await expect(page.getByText('Escribe un nombre')).toBeVisible();
});
```

```shell
npx playwright test e2e/saludo.spec.ts
```

Una prueba unitaria del saludo comprueba cómo se transforma el nombre. MockMvc comprueba el enlace entre una petición y el controlador. La prueba E2E comprueba además que el formulario se muestra, se puede usar y presenta el resultado esperado. En un proyecto más amplio, se reservan las pruebas E2E para recorridos importantes y se automatiza el arranque del servidor con `webServer` en la configuración de Playwright.
