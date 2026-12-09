[Índice de Spring Boot](../index.md) · [Anterior: pruebas de integración](042%20Pruebas%20de%20integraci%C3%B3n.md)

Una prueba **end-to-end** (E2E) recorre la aplicación desde el punto de vista de quien la usa. Playwright abre el catálogo, inicia sesión y envía el formulario real. En el recorrido participan el servidor, MVC, Thymeleaf y la base de datos.

## Preparar el navegador

Desde la raíz del repositorio, empaqueta el JAR e instala las dependencias de navegador. `playwright.config.js` arranca el JAR en el puerto de pruebas y lo detiene al terminar.

```shell
./mvnw -pl catalog package
npm ci
npx playwright install chromium
npm run test:e2e
```

## Escribir el recorrido

En `e2e/catalog.spec.js`, `beforeEach` inicia sesión en cada prueba. Un caso guarda un producto y lo busca. El otro envía el formulario vacío y comprueba los avisos. Estos fragmentos usan las etiquetas visibles de la interfaz.

```javascript
const { expect, test } = require('@playwright/test');

test.beforeEach(async ({ page }) => {
  await page.goto('/products/new');
  await expect(page).toHaveURL(/\/login$/);
  await page.locator('input[name="username"]').fill('editor');
  await page.locator('input[name="password"]').fill('catalog-demo');
  await page.getByRole('button', { name: /sign in/i }).click();
  await expect(page).toHaveURL(/\/products\/new(?:\?continue)?$/);
});

test('saves a product and finds it in the catalog', async ({ page }) => {
  await page.getByLabel('Name', { exact: true }).fill('Practice notebook');
  await page.getByLabel('Brand', { exact: true }).fill('North Paper');
  await page.getByRole('button', { name: 'Save product' }).click();
  await expect(page.getByRole('status')).toHaveText('Product saved: Practice notebook');

  await page.getByLabel('Product name').fill('practice');
  await page.getByRole('button', { name: 'Search' }).click();
  await expect(page.getByRole('row', { name: 'Practice notebook North Paper' })).toBeVisible();
});

test('shows validation messages for both fields', async ({ page }) => {
  await page.getByRole('button', { name: 'Save product' }).click();
  await expect(page.getByText('Enter a name')).toBeVisible();
  await expect(page.getByText('Enter a brand')).toBeVisible();
});
```

El repositorio incluye además una prueba que verifica el alta REST, la consulta GraphQL y el documento OpenAPI. La sesión de navegador se comparte en esas peticiones. El token CSRF se añade a las peticiones `POST`. [Spring Security en el catálogo](../03-Seguridad/031%20Spring%20Security.md)
