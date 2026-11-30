[Índice de Spring Boot](../index.md) · [Thymeleaf y formularios](011%20Thymeleaf%20y%20formularios.md) · [API REST y validación](012%20API%20REST%20y%20validaci%C3%B3n.md)

## Qué es Spring MVC

**Spring MVC** es el módulo web de Spring que relaciona las peticiones HTTP con los métodos de los controladores y prepara sus respuestas. En el proyecto del catálogo se incorpora con el starter `spring-boot-starter-webmvc`.

En una página renderizada en el servidor, MVC distingue tres piezas. El **modelo** reúne los datos disponibles para mostrar en la página, la **vista** los presenta y el **controlador** recibe la petición y coordina la operación. El objeto `Model` que utiliza el controlador para pasar datos a Thymeleaf cumple una función distinta de las clases del paquete `model` que representan el dominio.

![Spring MVC dirige cada petición al controlador y permite responder con una vista HTML o con datos JSON.](../recursos/Spring%20MVC%20de%20la%20petici%C3%B3n%20a%20la%20respuesta.svg)

1. El `DispatcherServlet` actúa como punto de entrada de Spring MVC. Localiza el método que corresponde a la ruta y al método HTTP.
2. Spring MVC prepara los argumentos del método. Por ejemplo, convierte un identificador de la URL a `Long` o lee el JSON del cuerpo.
3. El controlador delega el trabajo en el servicio y prepara la respuesta. Con `@Controller` puede proporcionar un modelo y el nombre de una vista. Con `@RestController`, el valor devuelto va al cuerpo de la respuesta, normalmente como JSON en el catálogo.

El mismo mecanismo de Spring MVC permite servir [páginas con Thymeleaf](011%20Thymeleaf%20y%20formularios.md) y construir una [API REST](012%20API%20REST%20y%20validaci%C3%B3n.md).

## De dónde vienen los datos de una petición

| Si el dato viene de… | Se utiliza | Ejemplo |
| --- | --- | --- |
| Un segmento de la ruta | `@PathVariable` | `GET /api/productos/12` |
| La cadena de consulta, después de `?` | `@RequestParam` | `GET /api/productos?nombre=cuaderno` |
| El cuerpo de la petición | `@RequestBody` | `POST /api/productos` con un objeto JSON |

Los fragmentos siguientes pertenecen al controlador del catálogo. La clase declara `@RequestMapping("/api/productos")`, que añade ese prefijo a sus rutas.

### Parámetro de ruta con `@PathVariable`

`GET /api/productos/12` identifica un producto concreto. En `"/{id}"`, las llaves marcan el segmento variable. Spring toma `12` de la URL y lo convierte a `Long` antes de llamar a `obtener`.

```java
@GetMapping("/{id}")
public ResponseEntity<ProductoSalida> obtener(@PathVariable Long id) {
    return ResponseEntity.of(catalogo.buscar(id));
}
```

Si el identificador es numérico pero el producto no existe, el ejemplo devuelve `404 Not Found`. Si se envía `/api/productos/abc`, Spring devuelve `400 Bad Request` porque ese segmento no puede convertirse en un número.

### Parámetro de consulta con `@RequestParam`

`GET /api/productos?nombre=cuaderno` consulta la colección con un filtro. `nombre=cuaderno` aparece después de `?` y no cambia la ruta del controlador. Se pueden enviar varios parámetros separados por `&`.

```java
@GetMapping
public List<ProductoSalida> listar(@RequestParam(defaultValue = "") String nombre) {
    return catalogo.listar(nombre);
}
```

Si falta `nombre` o llega vacío, este método recibe la cadena vacía y muestra los productos sin filtrar. Un parámetro declarado con `@RequestParam` sin valor por defecto es obligatorio salvo que se indique, por ejemplo, `required = false`.

### Datos serializados con `@RequestBody`

`POST /api/productos` lleva los datos del nuevo producto en el cuerpo. La cabecera `Content-Type: application/json` indica el formato. Spring MVC **deserializa** el JSON, es decir, lo convierte en un objeto Java `ProductoEntrada`.

```http
POST /api/productos HTTP/1.1
Host: localhost:8080
Content-Type: application/json

{"nombre":"Cuaderno A5","marca":"Papel Norte"}
```

```java
@PostMapping
public ResponseEntity<ProductoSalida> crear(@Valid @RequestBody ProductoEntrada entrada) {
    var producto = catalogo.crear(entrada);
    return ResponseEntity.created(URI.create("/api/productos/" + producto.id())).body(producto);
}
```

`@RequestBody` indica de dónde se obtienen los datos. `@Valid` aplica las restricciones del DTO una vez convertido. Con datos válidos, el método responde `201 Created`. Un JSON mal formado o unos campos inválidos suelen producir `400 Bad Request`, aunque se trata de errores distintos.

## Comprobar el resultado

En la [práctica con Swagger UI](014%20OpenAPI%20y%20Swagger%20UI.md) se puede crear un producto, usar el identificador obtenido para consultarlo y comparar el listado con y sin el filtro `nombre`. El [diagrama del POST](../00-Fundamentos/008%20Flujo%20de%20una%20petici%C3%B3n%20POST.md) muestra qué camino sigue el cuerpo de la petición.
