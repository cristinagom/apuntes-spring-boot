[Índice de Spring Boot](../index.md) · [Siguiente: API REST](012%20API%20REST%20y%20validaci%C3%B3n.md) · [Spring MVC](010%20Spring%20MVC.md)

Un `@Controller` puede devolver el nombre de una vista. Con Thymeleaf, Spring busca la plantilla correspondiente en `src/main/resources/templates`. El objeto `Model` contiene los datos que el controlador entrega a esa plantilla. Un método de `@RestController` escribe su valor de retorno en el cuerpo HTTP.

Los starters de Thymeleaf y Validation se indican en [Maven y configuración](../00-Fundamentos/002%20Arquitectura%20de%20un%20proyecto%20Spring%20Boot.md).

## Cómo se leen las expresiones de Thymeleaf

En `th:text="${product.name}"`, `th:` es el prefijo del atributo y `text` indica qué hace Thymeleaf con la etiqueta. El valor entre comillas es una expresión. El formulario puede usar `th:object` para seleccionar un objeto y `th:field` para enlazar un campo.

| Notación | Qué hace | Ejemplo |
| --- | --- | --- |
| `${...}` | Lee una variable del modelo, una propiedad o el resultado de una operación. | `th:text="${product.name}"` muestra el nombre del producto. |
| `*{...}` | Accede a una propiedad del objeto seleccionado por `th:object`. | Con `th:object="${product}"`, `th:field="*{name}"` enlaza el campo `name`. |
| `@{...}` | Genera una URL y puede incluir parámetros. | `th:href="@{/products}"` enlaza con el listado. |
| `#{...}` | Busca un texto por su clave en los archivos de mensajes. | `th:text="#{catalog.title}"` lee la clave `catalog.title` de `messages.properties`. |
| `~{...}` | Selecciona un fragmento reutilizable de una plantilla. | `th:replace="~{layout :: header}"` sustituye la etiqueta por el fragmento `header` de `layout.html`. |

[Sintaxis estándar de Thymeleaf](https://www.thymeleaf.org/doc/tutorials/3.1/usingthymeleaf.html#standard-expression-syntax)

### Las barras verticales en `saludo.html`

Las barras verticales `|...|` delimitan una **sustitución literal**. Thymeleaf conserva el texto que hay entre ellas y sustituye cada expresión por su valor. Esta es la línea del proyecto [Spring Boot Saludos](https://github.com/cristinagom/spring-boot-saludos/blob/main/src/main/resources/templates/saludo.html).

```html
<h1 th:text="|Saludo: ${mensaje}|">Saludo</h1>
```

`Saludo: ` es el texto fijo y `${mensaje}` lee el valor que el controlador añadió al modelo con el nombre `mensaje`. Si su valor es `Hola Leia`, el navegador recibe `<h1>Saludo: Hola Leia</h1>`. Las barras solo delimitan la expresión en la plantilla. Aquí la concatenación equivalente es `'Saludo: ' + ${mensaje}`. [Sustituciones literales en Thymeleaf](https://www.thymeleaf.org/doc/tutorials/3.1/usingthymeleaf.html#literal-substitutions)

### Cuándo aparecen paréntesis

- En `@{/products(name=${product.name})}` los paréntesis introducen los parámetros de la URL. Thymeleaf genera una dirección como `/products?name=Notebook`. En una ruta con un hueco, como `@{/api/products/{id}(id=${product.id})}`, el parámetro rellena ese hueco. Una URL fija como `@{/products}` se escribe sin paréntesis.
- En `${#fields.hasErrors('name')}` los paréntesis contienen el argumento del método `hasErrors`. En `#{catalog.welcome(${user.name})}` contienen el valor que se pasa al mensaje traducible.
- Dentro de una expresión también sirven para agrupar operaciones. Por ejemplo, `${(price + tax) * units}` calcula primero la suma.

También se puede escribir una expresión dentro del texto de una etiqueta. `[[${product.name}]]` inserta texto escapado como `th:text`. `[(${trustedHtml})]` inserta HTML directamente y se reserva para contenido HTML de confianza. [Expresiones en el texto de una etiqueta](https://www.thymeleaf.org/doc/tutorials/3.1/usingthymeleaf.html#expression-inlining)

## El servicio de saludo

`GreetingService` prepara el mensaje que utilizan los controladores. La clase se guarda en el paquete `es.iesteis.inventory.service`.

```java
package es.iesteis.inventory.service;

import org.springframework.stereotype.Service;

@Service
public class GreetingService {
    public String greet(String name) {
        return "Hello, " + name.strip();
    }
}
```

El siguiente controlador de ejemplo permite probar el saludo como texto en `/greeting/Leia`. Si el proyecto ya incluye una clase para esa ruta, se sustituye su código para evitar declarar dos veces la misma ruta.

```java
package es.iesteis.inventory.controller;

import es.iesteis.inventory.service.GreetingService;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class GreetingController {
    private final GreetingService service;

    public GreetingController(GreetingService service) {
        this.service = service;
    }

    @GetMapping("/greeting/{name}")
    public String greet(@PathVariable String name) {
        return service.greet(name);
    }
}
```

## El formulario MVC

Las dos clases siguientes se guardan en el paquete `es.iesteis.inventory.controller`.

```java
package es.iesteis.inventory.controller;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

public class GreetingForm {
    @NotBlank(message = "Enter a name")
    @Size(max = 30, message = "El name puede tener hasta 30 caracteres")
    private String name;

    public String getName() { return name; }
    public void setNombre(String name) { this.name = name; }
}
```

```java
package es.iesteis.inventory.controller;

import es.iesteis.inventory.service.GreetingService;
import jakarta.validation.Valid;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.validation.BindingResult;
import org.springframework.web.bind.annotation.*;

@Controller
public class GreetingWebController {
    private final GreetingService service;

    public GreetingWebController(GreetingService service) {
        this.service = service;
    }

    @GetMapping("/greetings/new")
    public String form(Model model) {
        model.addAttribute("greetingForm", new GreetingForm());
        return "greeting-form";
    }

    @PostMapping("/greetings")
    public String submit(@Valid @ModelAttribute("greetingForm") GreetingForm form,
                         BindingResult result, Model model) {
        if (result.hasErrors()) {
            return "greeting-form";
        }
        model.addAttribute("message", service.greet(form.getName()));
        return "greeting";
    }
}
```

Crea `templates/greeting-form.html` con el formulario. `th:action` genera la URL, `th:object` selecciona el atributo del modelo, `th:field` enlaza el campo y `th:errors` dibuja sus errores.

```html
<!doctype html>
<html lang="en" xmlns:th="http://www.thymeleaf.org">
<head><meta charset="utf-8"><title>Greeting</title></head>
<body>
  <form method="post" th:action="@{/greetings}" th:object="${greetingForm}">
    <label for="name">Name</label>
    <input id="name" th:field="*{name}">
    <p th:errors="*{name}"></p>
    <button>Submit</button>
  </form>
</body>
</html>
```

Crea también `templates/greeting.html`. `th:text` inserta el mensaje como texto escapado.

```html
<!doctype html>
<html lang="en" xmlns:th="http://www.thymeleaf.org">
<head><meta charset="utf-8"><title>Greeting result</title></head>
<body><h1 th:text="${message}">Greeting</h1></body>
</html>
```

Visita `/greetings/new` y prueba un nombre válido y otro en blanco. `BindingResult` se declara inmediatamente después del objeto validado. Así el método puede devolver la plantilla con los datos y mensajes del formulario. En un POST que guarda datos, suele interesar redirigir a un GET tras el éxito para evitar reenvíos al recargar.

El mismo formulario se utiliza en la [práctica de CSS y Tailwind](013%20CSS%20y%20Tailwind.md). La [prueba de extremo a extremo](../04-Pruebas/043%20Pruebas%20de%20extremo%20a%20extremo.md) comprueba un recorrido similar con el formulario del catálogo.
