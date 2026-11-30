[Índice de Spring Boot](../index.md) · [Implementación del servicio y repositorio](../02-SQL/021%20Spring%20Data%20JPA%20y%20SQL.md) · [Cómo recibe los datos Spring MVC](010%20Spring%20MVC%20y%20datos%20de%20la%20petici%C3%B3n.md)

## Qué es una API REST

Una **API** es un contrato que permite que otros programas utilicen las operaciones de la aplicación. **REST** es un estilo de arquitectura para diseñar ese intercambio alrededor de recursos. En esta unidad se practica sobre HTTP. Cada petición lleva la información necesaria para poder procesarla, como el método, la URL y, cuando corresponde, el cuerpo.

El catálogo expone una colección de productos en `/api/productos` y un producto concreto en `/api/productos/12`. La URL identifica el recurso. El método HTTP expresa la operación. La respuesta incluye un código de estado y puede incluir una representación, habitualmente JSON en estos ejemplos. El controlador interpreta la petición y delega la lógica del catálogo en el servicio.

```mermaid
sequenceDiagram
    participant C as Cliente
    participant A as API del catálogo
    C->>A: GET /api/productos/12
    A-->>C: 200 OK y producto en JSON
```

| Petición | Entrada | Resultado habitual |
| --- | --- | --- |
| `GET /api/productos` | Filtro opcional en la URL | `200` con una lista |
| `GET /api/productos/12` | ID con `@PathVariable` | `200` o `404` |
| `POST /api/productos` | JSON con `@RequestBody` | `201` y ubicación, o `400` |
| `PUT /api/productos/12` | Datos de reemplazo | `200` o `204` |
| `DELETE /api/productos/12` | ID | `204` tras borrar |

## Contrato de entrada y de salida

Un DTO fija qué datos cruzan la API. El [capítulo de DTO y mapeadores](../00-Fundamentos/006%20DTO%20y%20mapeadores.md) muestra cómo se transforma un objeto del modelo. `ProductoEntrada` recibe nombre y marca. `ProductoSalida` añade el ID asignado por la aplicación. Guarda cada record público en su archivo dentro de `es.iesteis.inventario.dto`.

```java
package es.iesteis.inventario.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

public record ProductoEntrada(
    @NotBlank @Size(max = 150) String nombre,
    @NotBlank @Size(max = 120) String marca
) {}
```

```java
package es.iesteis.inventario.dto;

public record ProductoSalida(Long id, String nombre, String marca) {}
```

## Controlador

`@Valid` activa las restricciones del DTO. Los parámetros de ruta, de consulta y del cuerpo proceden de partes distintas de la petición. `ResponseEntity` permite fijar el estado y la cabecera `Location` al crear.

```java
package es.iesteis.inventario.controller;

import java.net.URI;
import java.util.List;
import es.iesteis.inventario.dto.*;
import es.iesteis.inventario.service.CatalogoService;
import jakarta.validation.Valid;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/productos")
public class ProductoApi {
    private final CatalogoService catalogo;

    public ProductoApi(CatalogoService catalogo) {
        this.catalogo = catalogo;
    }

    @GetMapping
    public List<ProductoSalida> listar(@RequestParam(defaultValue = "") String nombre) {
        return catalogo.listar(nombre);
    }

    @GetMapping("/{id}")
    public ResponseEntity<ProductoSalida> obtener(@PathVariable Long id) {
        return ResponseEntity.of(catalogo.buscar(id));
    }

    @PostMapping
    public ResponseEntity<ProductoSalida> crear(@Valid @RequestBody ProductoEntrada entrada) {
        var producto = catalogo.crear(entrada);
        return ResponseEntity.created(URI.create("/api/productos/" + producto.id())).body(producto);
    }
}
```

## Qué validar en cada capa

En la frontera HTTP comprueba si el dato existe, tiene formato válido y cumple los límites de longitud. En el servicio resuelve reglas que dependen del catálogo, por ejemplo si un producto ya está registrado. Si una regla de unicidad debe mantenerse ante escrituras concurrentes, usa además una restricción en la base.

El controlador y su manejador traducen los problemas al lenguaje de HTTP. La [gestión de excepciones en Java](../00-Fundamentos/007%20Gesti%C3%B3n%20de%20excepciones.md) explica cómo se señalan y se propagan antes de llegar aquí. Un JSON mal formado y un DTO con campos inválidos dan habitualmente `400`. Son casos distintos. Para personalizar el segundo, un `@RestControllerAdvice` puede recoger los errores de `MethodArgumentNotValidException` y devolver un `ProblemDetail` con una lista de campos. Limita el advice a los controladores REST para que los formularios sigan mostrando sus mensajes en HTML.

```java
package es.iesteis.inventario.controller;

import org.springframework.http.HttpStatus;
import org.springframework.http.ProblemDetail;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.annotation.*;

@RestControllerAdvice(assignableTypes = ProductoApi.class)
public class ErroresApi {
    public record ErrorCampo(String campo, String mensaje) {}

    @ExceptionHandler(MethodArgumentNotValidException.class)
    public ProblemDetail validacion(MethodArgumentNotValidException ex) {
        var problema = ProblemDetail.forStatus(HttpStatus.BAD_REQUEST);
        problema.setTitle("Datos de entrada inválidos");
        problema.setProperty("errores", ex.getBindingResult().getFieldErrors().stream()
            .map(error -> new ErrorCampo(error.getField(), error.getDefaultMessage()))
            .toList());
        return problema;
    }
}
```

Después de implementar JPA, prueba estos casos en local.

```shell
curl -i -H 'Content-Type: application/json' \
  -d '{"nombre":"Cuaderno A5","marca":"Papel Norte"}' \
  http://localhost:8080/api/productos
curl -i 'http://localhost:8080/api/productos?nombre=cuaderno'
curl -i -H 'Content-Type: application/json' \
  -d '{"nombre":"","marca":"Papel Norte"}' http://localhost:8080/api/productos
```

[Práctica: probar la API con Swagger UI](014%20OpenAPI%20y%20Swagger%20UI.md).
