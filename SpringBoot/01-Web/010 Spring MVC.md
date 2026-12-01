[Índice de Spring Boot](../index.md) · [Thymeleaf y formularios](011%20Thymeleaf%20y%20formularios.md) · [API REST y validación](012%20API%20REST%20y%20validaci%C3%B3n.md)

## Qué es Spring MVC

**Spring MVC** es el módulo web de Spring que relaciona las peticiones HTTP con los métodos de los controladores y prepara sus respuestas. En el proyecto del catálogo se incorpora con el starter `spring-boot-starter-webmvc`.

En una página renderizada en el servidor, MVC distingue tres piezas. El **modelo** reúne los datos disponibles para mostrar en la página, la **vista** los presenta y el **controlador** recibe la petición y coordina la operación. El objeto `Model` que utiliza el controlador para pasar datos a Thymeleaf cumple una función distinta de las clases del paquete `model` que representan el dominio.

![Spring MVC dirige cada petición al controlador y permite responder con una vista HTML o con datos JSON.](../recursos/Spring%20MVC%20de%20la%20petici%C3%B3n%20a%20la%20respuesta.svg)

1. El `DispatcherServlet` actúa como punto de entrada de Spring MVC. Localiza el método que corresponde a la ruta y al método HTTP.
2. Spring MVC prepara los argumentos del método. Por ejemplo, convierte un identificador de la URL a `Long` o lee el JSON del cuerpo.
3. El controlador delega el trabajo en el servicio y prepara la respuesta. Con `@Controller` puede proporcionar un modelo y el nombre de una vista. Con `@RestController`, el valor devuelto va al cuerpo de la respuesta, normalmente como JSON en el catálogo.

Las anotaciones `@GetMapping` y `@PostMapping` indican qué método Java atiende un `GET` o un `POST`. En el catálogo, `GET /productos` muestra el listado y `POST /api/productos` da de alta un producto. El cuerpo de entrada y el formato de la respuesta se deciden por separado.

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

### Cuerpo de la petición con `@RequestBody`

El **cuerpo de la petición** (*request body*) es el contenido que el cliente envía después de las cabeceras. En `POST /api/productos` contiene los datos del nuevo producto. La cabecera `Content-Type: application/json` indica que llegan en JSON.

```http
POST /api/productos HTTP/1.1
Host: localhost:8080
Content-Type: application/json

{"nombre":"Libreta A6","marca":"Papel Norte"}
```

```java
@PostMapping(consumes = MediaType.APPLICATION_JSON_VALUE)
public ResponseEntity<ProductoSalida> crear(@Valid @RequestBody ProductoEntrada entrada) {
    var producto = catalogo.crear(entrada);
    var ubicacion = ServletUriComponentsBuilder.fromCurrentRequestUri()
        .path("/{id}").buildAndExpand(producto.id()).toUri();
    return ResponseEntity.created(ubicacion).body(producto);
}
```

`@RequestBody` indica a Spring que lea el cuerpo y **deserialice** el JSON, es decir, que lo convierta en un objeto `ProductoEntrada`. Después, `@Valid` comprueba las restricciones del DTO. Si el JSON está mal formado o los campos incumplen esas restricciones, Spring puede responder `400 Bad Request`. `consumes` declara que este método recibe JSON. [Documentación de `@RequestBody`](https://docs.spring.io/spring-framework/reference/web/webmvc/mvc-controller/ann-methods/requestbody.html)

Un formulario HTML enviado mediante `POST` también puede llevar los campos en el cuerpo. El formulario del catálogo envía `nombre=Libreta+A6&marca=Papel+Norte` con `Content-Type: application/x-www-form-urlencoded`. El controlador web usa `@ModelAttribute` para recoger esos campos en un objeto Java. [Thymeleaf y formularios](011%20Thymeleaf%20y%20formularios.md)

## Cuerpo de la respuesta

El **cuerpo de la respuesta** (*response body*) es el contenido que el servidor devuelve al cliente. En la siguiente respuesta del alta, `201 Created` es el estado, `Location` indica la URL del producto creado y, tras la línea en blanco, el JSON es el cuerpo. El `Content-Type` de la respuesta indica cómo interpretar ese contenido.

```http
HTTP/1.1 201 Created
Location: http://localhost:8080/api/productos/4
Content-Type: application/json

{"id":4,"nombre":"Libreta A6","marca":"Papel Norte"}
```

El método `crear` usa `ResponseEntity` para indicar el estado, las cabeceras y el objeto que va en el cuerpo. Spring **serializa** el objeto `ProductoSalida`, es decir, lo convierte en JSON. Una respuesta `204 No Content` lleva el estado y las cabeceras que correspondan y sale sin cuerpo. [Documentación de `ResponseEntity`](https://docs.spring.io/spring-framework/reference/web/webmvc/mvc-controller/ann-methods/responseentity.html)

### Escribir directamente en el cuerpo con `@ResponseBody`

En un `@Controller`, `@ResponseBody` indica que Spring debe escribir el valor devuelto por el método en el cuerpo. `@RestController` combina `@Controller` y `@ResponseBody`, por eso el `listar` de la API del catálogo devuelve la lista de productos como JSON. En el proyecto de saludos, el controlador usa `@ResponseBody` en el método que envía el texto `Hola Leia`. [Documentación de `@ResponseBody`](https://docs.spring.io/spring-framework/reference/web/webmvc/mvc-controller/ann-methods/responsebody.html)

El formato depende del contenido y de cómo se prepara la respuesta. Por ejemplo, podemos enviar texto con `text/plain`, HTML con `text/html`, datos con `application/json` o un fichero PDF con `application/pdf`. Para enviar HTML escrito en Java, podríamos devolver `ResponseEntity.ok().contentType(MediaType.TEXT_HTML).body("<h1>Catálogo</h1>")` desde un método del controlador.

### Generar el HTML con Thymeleaf

En el controlador web del catálogo, el método `listado` devuelve `"productos"` como **nombre de la vista** y añade los datos al `Model`.

```java
@GetMapping("/productos")
public String listado(@RequestParam(defaultValue = "") String nombre, Model modelo) {
    modelo.addAttribute("productos", catalogo.listar(nombre));
    modelo.addAttribute("nombre", nombre);
    return "productos";
}
```

Thymeleaf procesa `templates/productos.html` con los datos del modelo en el servidor. El navegador recibe el **HTML generado** en el cuerpo de la respuesta, con `Content-Type: text/html`. [Valores de retorno de un controlador Spring MVC](https://docs.spring.io/spring-framework/reference/web/webmvc/mvc-controller/ann-methods/return-types.html)

## Comprobar el resultado

En la [práctica con Swagger UI](014%20OpenAPI%20y%20Swagger%20UI.md), crea un producto y compara el JSON que envías con el que recibes. Abre también `/productos` y `/api/productos` y busca el `Content-Type` de ambas respuestas en la pestaña **Red** de las herramientas del navegador. El [diagrama del POST](../00-Fundamentos/008%20Flujo%20de%20una%20petici%C3%B3n%20POST.md) muestra qué camino sigue el cuerpo de la petición.
