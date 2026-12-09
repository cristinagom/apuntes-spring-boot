[Índice de Spring Boot](../index.md) · [Entidades y repositorios con JPA](../02-SQL/021%20Spring%20Data%20JPA%20y%20SQL.md) · [Spring MVC](010%20Spring%20MVC.md)

## Qué es una API REST

Una **API** es un contrato que permite que otros programas utilicen las operaciones de la aplicación. **REST** es un estilo de arquitectura para diseñar ese intercambio alrededor de recursos. En esta unidad se practica sobre HTTP. Cada petición lleva la información necesaria para poder procesarla, como el método, la URL y, cuando corresponde, el cuerpo.

El catálogo expone una colección de productos en `/api/products` y un producto concreto en `/api/products/12`. La URL identifica el recurso. El método HTTP expresa la operación. La respuesta incluye un código de estado y puede incluir una representación, habitualmente JSON en estos ejemplos. El controlador interpreta la petición y delega la lógica del catálogo en el servicio.

```mermaid
sequenceDiagram
    participant C as Cliente
    participant A as API del catálogo
    C->>A: GET /api/products/12
    A-->>C: 200 OK y producto en JSON
```

| Petición | Entrada | Resultado habitual |
| --- | --- | --- |
| `GET /api/products` | Filtro opcional en la URL | `200` con una lista |
| `GET /api/products/12` | ID con `@PathVariable` | `200` o `404` |
| `POST /api/products` | JSON con `@RequestBody` | `201` y ubicación, o `400` |

En una ampliación, `PUT /api/products/12` podría actualizar el producto y `DELETE /api/products/12` eliminarlo.

## Contrato de entrada y de salida

Un DTO fija qué datos cruzan la API. El [capítulo de DTO y mapeadores](../00-Fundamentos/006%20DTO%20y%20mapeadores.md) muestra cómo se transforma un objeto del modelo. `ProductInput` recibe nombre y marca. `ProductOutput` añade el ID asignado por la aplicación. Guarda cada record público en su archivo dentro de `es.iesteis.inventory.dto`.

```java
package es.iesteis.inventory.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

public record ProductInput(
    @NotBlank @Size(max = 150) String name,
    @NotBlank @Size(max = 120) String brand
) {}
```

```java
package es.iesteis.inventory.dto;

public record ProductOutput(Long id, String name, String brand) {}
```

## Controlador

`@Valid` activa las restricciones del DTO. Los parámetros de ruta, de consulta y del cuerpo proceden de partes distintas de la petición. `ResponseEntity` permite fijar el estado y la cabecera `Location` al crear.

```java
package es.iesteis.inventory.controller;

import es.iesteis.inventory.dto.ProductInput;
import es.iesteis.inventory.dto.ProductOutput;
import es.iesteis.inventory.service.CatalogService;
import jakarta.validation.Valid;
import java.util.List;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.servlet.support.ServletUriComponentsBuilder;

@RestController
@RequestMapping("/api/products")
public class ProductApi {
    private final CatalogService catalog;

    public ProductApi(CatalogService catalog) {
        this.catalog = catalog;
    }

    @GetMapping
    public List<ProductOutput> findProducts(@RequestParam(defaultValue = "") String name) {
        return catalog.findProducts(name);
    }

    @GetMapping("/{id}")
    public ResponseEntity<ProductOutput> getById(@PathVariable Long id) {
        return ResponseEntity.of(catalog.findById(id));
    }

    @PostMapping(consumes = MediaType.APPLICATION_JSON_VALUE)
    public ResponseEntity<ProductOutput> create(@Valid @RequestBody ProductInput input) {
        var product = catalog.create(input);
        var location = ServletUriComponentsBuilder.fromCurrentRequestUri()
            .path("/{id}").buildAndExpand(product.id()).toUri();
        return ResponseEntity.created(location).body(product);
    }
}
```

## Qué validar en cada capa

En la frontera HTTP comprueba si el dato existe, tiene formato válido y cumple los límites de longitud. En el servicio resuelve reglas que dependen del catálogo, por ejemplo si un producto ya está registrado. Si una regla de unicidad debe mantenerse ante escrituras concurrentes, usa además una restricción en la base.

El controlador y su manejador traducen los problemas al lenguaje de HTTP. La [gestión de excepciones en Java](../00-Fundamentos/007%20Gesti%C3%B3n%20de%20excepciones.md) explica cómo se señalan y se propagan antes de llegar aquí. Un JSON mal formado y un DTO con campos inválidos dan habitualmente `400`. Son casos distintos. Para personalizar el segundo, un `@RestControllerAdvice` puede recoger los errores de `MethodArgumentNotValidException` y devolver un `ProblemDetail` con una lista de campos. Limita el advice a los controladores REST para que los formularios sigan mostrando sus mensajes en HTML.

```java
package es.iesteis.inventory.controller;

import org.springframework.http.HttpStatus;
import org.springframework.http.ProblemDetail;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.annotation.*;

@RestControllerAdvice(assignableTypes = ProductApi.class)
public class ApiErrors {
    public record FieldError(String field, String message) {}

    @ExceptionHandler(MethodArgumentNotValidException.class)
    public ProblemDetail validation(MethodArgumentNotValidException ex) {
        var problem = ProblemDetail.forStatus(HttpStatus.BAD_REQUEST);
        problem.setTitle("Invalid input");
        problem.setProperty("errors", ex.getBindingResult().getFieldErrors().stream()
            .map(error -> new FieldError(error.getField(), error.getDefaultMessage()))
            .toList());
        return problem;
    }
}
```

Arranca el catálogo e inicia sesión como `editor`. En Swagger UI, envía primero un producto con `name` y `brand` y comprueba el `201 Created`. Repite el POST con `name` vacío para observar el `400 Bad Request`. El catálogo también permite filtrar la colección con `GET /api/products?name=notebook`.


[Práctica: probar la API con Swagger UI](014%20OpenAPI%20y%20Swagger%20UI.md).
