[Índice de Spring Boot](../index.md) · [Aplicación de ejemplo](003%20Aplicaci%C3%B3n%20de%20ejemplo.md) · [Siguiente: excepciones](007%20Gesti%C3%B3n%20de%20excepciones.md)

Un **DTO** (*Data Transfer Object*) reúne los datos que se entregan a otra parte de la aplicación. El **modelo** representa el concepto completo que usa la lógica del catálogo. Un **mapper** o mapeador convierte un objeto de un tipo en otro.

En el catálogo de productos, la clase`Product` tiene un identificador, un nombre y las existencias. Un listado público puede mostrar únicamente el nombre y si el producto está disponible. Las existencias exactas se usan para obtener ese resultado.

```mermaid
flowchart LR
    A["Product<br/>1 · Notebook · 3 units"] --> B["ProductMapper"]
    B --> C["ProductSummary<br/>1 · Notebook · available"]
```

| Pieza          | Pregunta que responde                                       |
| -------------- | ----------------------------------------------------------- |
| Modelo         | ¿Qué datos representan al producto dentro del catálogo?     |
| DTO de salida  | ¿Qué datos necesita el consumidor en este caso de uso?      |
| DTO de entrada | ¿Qué información debe entregar quien solicita la operación? |
| Mapper         | ¿Cómo se transforma una representación en la otra?          |

## DTO de salida y mapeo manual

Cada tipo público se guarda en su propio archivo. El ejemplo reutiliza el record `Product` del catálogo.

```java
package es.iesteis.catalog.dto;

public record ProductSummary(long id, String name, boolean available) {}
```

```java
package es.iesteis.catalog.mapper;

import es.iesteis.catalog.dto.ProductSummary;
import es.iesteis.catalog.model.Product;

public final class ProductMapper {
    private ProductMapper() {}

    public static ProductSummary toSummary(Product product) {
        return new ProductSummary(
            product.id(), product.name(), product.stock() > 0
        );
    }
}
```

`ProductMapper.toSummary(new Product(1L, "Notebook", 3))` produce `ProductSummary[id=1, name=Notebook, available=true]`. Aquí el mapeador se limita a expresar la disponibilidad que resulta de las existencias. Si el catálogo incorpora una regla de venta adicional, como reservas o un mínimo de stock, esa decisión corresponde al servicio.

Para dar de alta un producto, un DTO de entrada podría ser `NewProduct(String name, int initialStock)`. El identificador lo asignaría el catálogo, por lo que no forma parte del dato que se solicita para el alta. Un formulario y una API pueden reutilizar el mismo servicio y presentar formatos de entrada distintos.

**Actividad.** Se propone otro DTO para inventario con nombre y número de unidades. ¿Qué datos aparecerían en ambos DTO? ¿Cuál se usaría para emitir un informe interno?
