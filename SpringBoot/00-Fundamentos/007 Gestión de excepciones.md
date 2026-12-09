[Índice de Spring Boot](../index.md) · [DTO y mapeadores](006%20DTO%20y%20mapeadores.md)

Una **excepción** interrumpe el flujo normal de un método. Se lanza con `throw` y se puede tratar con `try` y `catch` cuando hay una respuesta prevista. El tipo permite distinguir los problemas sin depender del texto del mensaje.

En el catálogo, la búsqueda en el repositorio devuelve `Optional.empty()` cuando un identificador no existe. El servicio interpreta esa ausencia al ejecutar la consulta de stock. Si consultar ese producto exige que exista, el servicio puede lanzar una excepción específica.

```mermaid
flowchart LR
    A["Search product 99"] --> R["Repositorio<br/>Optional vacío"]
    R --> S["Servicio<br/>ProductNotFoundException"]
    S --> C["Límite de la aplicación<br/>Mensaje para quien query"]
```

## Crear y lanzar una excepción propia

```java
package es.iesteis.catalog.service;

public class ProductNotFoundException extends RuntimeException {
    public ProductNotFoundException(long id) {
        super("Product not found " + id);
    }
}
```

En `ProductService`, la excepción sustituye a `IllegalArgumentException` dentro del método que ya se usaba en el catálogo.

```java
public int findStock(long id) {
    return repository.findById(id)
        .map(Product::stock)
        .orElseThrow(() -> new ProductNotFoundException(id));
}
```

## Decidir dónde tratarla

En una ejecución de consola, el método que muestra el resultado puede tratar el error esperado y continuar. El servicio conserva la misma regla aunque más adelante cambie el modo de presentar el mensaje.

```java
try {
    System.out.println(controller.showStock(99L));
} catch (ProductNotFoundException ex) {
    System.out.println(ex.getMessage());
}
```

| Caso | Tratamiento en el catálogo |
| --- | --- |
| La consulta en memoria no encuentra un registro. | El repositorio devuelve `Optional.empty()`. |
| El caso de uso necesita un producto que no existe. | El servicio lanza `ProductNotFoundException`. |
| La consulta finaliza con un error previsto. | El código que presenta el resultado decide el mensaje o la acción. |
| Aparece un fallo inesperado. | Se deja propagar hasta el nivel que pueda gestionarlo y se conserva la causa para el diagnóstico. |

`ProductNotFoundException` extiende `RuntimeException`, por lo que Java no obliga a declararla con `throws`. En una excepción comprobada, como `IOException`, el compilador sí exige capturarla o declararla cuando corresponde. Capturar `Exception` en cada método dificulta distinguir el error esperado de un fallo de programación.

**Actividad.** Se consulta el producto `1` y luego el `99`. ¿En qué llamada se ejecuta el bloque `catch`? ¿Debe tratarse del mismo modo un producto existente con cero unidades?

[Siguiente: flujo de una petición POST](008%20Flujo%20de%20una%20petici%C3%B3n%20POST.md).
