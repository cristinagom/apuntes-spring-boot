[Índice de Spring Boot](../index.md) · [Patrones de diseño en Java](062%20Patrones%20de%20dise%C3%B1o%20en%20Java.md)

**SOLID** reúne cinco principios para diseñar clases que puedan cambiar y probarse con menos acoplamiento. Cada letra ayuda a formular una pregunta distinta sobre el diseño.

| Principio | Pregunta | Ejemplo en el catálogo |
| --- | --- | --- |
| **S · Responsabilidad única** | ¿Qué motivo obliga a cambiar esta clase? | Un servicio calcula el coste de entrega. Un controlador decide cómo mostrarlo. Cambiar el texto del mensaje afecta al controlador. |
| **O · Abierto a extensión, cerrado a modificación** | ¿Se puede incorporar una variante sin reescribir el código que funciona? | Una nueva `ReglaEntrega` se añade como implementación. El cálculo de `ServicioEntrega` sigue delegando en el contrato. |
| **L · Sustitución de Liskov** | ¿Cada implementación cumple las expectativas del contrato? | Las reglas de entrega admiten cantidades positivas y devuelven un coste válido. Una modalidad que lanza una excepción para una sola unidad rompe el contrato si esa cantidad está permitida. |
| **I · Segregación de interfaces** | ¿Está el consumidor obligado a conocer operaciones que no utiliza? | Una búsqueda del catálogo puede depender de `ConsultaCatalogo` sin incluir las operaciones de edición. |
| **D · Inversión de dependencias** | ¿La regla de negocio depende de un contrato o de un detalle técnico? | `ProductoService` depende de `ProductoRepository`. El repositorio en memoria es una implementación posible. |

## Un ejemplo de interfaces pequeñas

```java
import es.iesteis.catalogo.model.Producto;
import java.util.Optional;

interface ConsultaCatalogo {
    Optional<Producto> buscarPorId(long id);
}

interface EdicionCatalogo {
    void guardar(Producto producto);
}

class ConsultaExistencias {
    private final ConsultaCatalogo catalogo;

    ConsultaExistencias(ConsultaCatalogo catalogo) {
        this.catalogo = catalogo;
    }

    int unidades(long id) {
        return catalogo.buscarPorId(id).map(Producto::existencias).orElse(0);
    }
}
```

El componente de lectura recibe solo el contrato que necesita. Un repositorio concreto puede implementar ambos contratos si permite consultar y editar. En este ejemplo, devolver cero ante un producto ausente forma parte de la regla de `ConsultaExistencias`. Un diseño en el que la ausencia deba distinguirse de un stock agotado puede devolver `OptionalInt` o lanzar una excepción propia.

La **inversión de dependencias** es una decisión de diseño sobre de qué tipos depende una clase. La **inyección de dependencias** es el mecanismo que entrega la implementación elegida. Un constructor puede facilitar ambos conceptos cuando declara una interfaz y recibe un objeto que la implementa.

**Actividad.** Se revisa qué principio está en juego si el componente de lectura empieza a renderizar HTML o si un repositorio de solo lectura tiene que implementar un método `guardar` que siempre falla.
