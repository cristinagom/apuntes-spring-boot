[Índice de Spring Boot](../index.md) · [Siguiente: API REST](012%20API%20REST%20y%20validaci%C3%B3n.md) · [Cómo recibe los datos Spring MVC](010%20Spring%20MVC%20y%20datos%20de%20la%20petici%C3%B3n.md)

Un `@Controller` puede devolver el nombre de una vista. Con Thymeleaf, Spring busca la plantilla correspondiente en `src/main/resources/templates`. El objeto `Model` contiene los datos que el controlador entrega a esa plantilla. Un método de `@RestController` escribe su valor de retorno en el cuerpo HTTP.

Los starters de Thymeleaf y Validation se indican en [Maven y configuración](../00-Fundamentos/002%20Arquitectura%20de%20un%20proyecto%20Spring%20Boot.md).

## El servicio de saludo

`SaludoService` prepara el mensaje que utilizan los controladores. La clase se guarda en el paquete `es.iesteis.inventario.service`.

```java
package es.iesteis.inventario.service;

import org.springframework.stereotype.Service;

@Service
public class SaludoService {
    public String saludar(String nombre) {
        return "Hola, " + nombre.strip();
    }
}
```

El siguiente controlador de ejemplo permite probar el saludo como texto en `/saludo/Leia`. Si el proyecto ya incluye una clase para esa ruta, se sustituye su código para evitar declarar dos veces la misma ruta.

```java
package es.iesteis.inventario.controller;

import es.iesteis.inventario.service.SaludoService;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class SaludoController {
    private final SaludoService servicio;

    public SaludoController(SaludoService servicio) {
        this.servicio = servicio;
    }

    @GetMapping("/saludo/{nombre}")
    public String saludar(@PathVariable String nombre) {
        return servicio.saludar(nombre);
    }
}
```

## El formulario MVC

Las dos clases siguientes se guardan en el paquete `es.iesteis.inventario.controller`.

```java
package es.iesteis.inventario.controller;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

public class SaludoForm {
    @NotBlank(message = "Escribe un nombre")
    @Size(max = 30, message = "El nombre puede tener hasta 30 caracteres")
    private String nombre;

    public String getNombre() { return nombre; }
    public void setNombre(String nombre) { this.nombre = nombre; }
}
```

```java
package es.iesteis.inventario.controller;

import es.iesteis.inventario.service.SaludoService;
import jakarta.validation.Valid;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.validation.BindingResult;
import org.springframework.web.bind.annotation.*;

@Controller
public class SaludoWebController {
    private final SaludoService servicio;

    public SaludoWebController(SaludoService servicio) {
        this.servicio = servicio;
    }

    @GetMapping("/saludos/nuevo")
    public String formulario(Model model) {
        model.addAttribute("saludoForm", new SaludoForm());
        return "form-saludo";
    }

    @PostMapping("/saludos")
    public String enviar(@Valid @ModelAttribute("saludoForm") SaludoForm form,
                         BindingResult resultado, Model model) {
        if (resultado.hasErrors()) {
            return "form-saludo";
        }
        model.addAttribute("mensaje", servicio.saludar(form.getNombre()));
        return "saludo";
    }
}
```

Crea `templates/form-saludo.html` con el formulario. `th:action` genera la URL, `th:object` selecciona el atributo del modelo, `th:field` enlaza el campo y `th:errors` dibuja sus errores.

```html
<!doctype html>
<html lang="es" xmlns:th="http://www.thymeleaf.org">
<head><meta charset="utf-8"><title>Saludo</title></head>
<body>
  <form method="post" th:action="@{/saludos}" th:object="${saludoForm}">
    <label for="nombre">Nombre</label>
    <input id="nombre" th:field="*{nombre}">
    <p th:errors="*{nombre}"></p>
    <button>Enviar</button>
  </form>
</body>
</html>
```

Crea también `templates/saludo.html`. `th:text` inserta el mensaje como texto escapado.

```html
<!doctype html>
<html lang="es" xmlns:th="http://www.thymeleaf.org">
<head><meta charset="utf-8"><title>Resultado del saludo</title></head>
<body><h1 th:text="${mensaje}">Saludo</h1></body>
</html>
```

Visita `/saludos/nuevo` y prueba un nombre válido y otro en blanco. `BindingResult` se declara inmediatamente después del objeto validado. Así el método puede devolver la plantilla con los datos y mensajes del formulario. En un POST que guarda datos, suele interesar redirigir a un GET tras el éxito para evitar reenvíos al recargar.

El mismo formulario se utiliza en la [práctica de CSS y Tailwind](013%20CSS%20y%20Tailwind.md) y en la [prueba de extremo a extremo](../03-Pruebas/033%20Pruebas%20de%20extremo%20a%20extremo.md).
