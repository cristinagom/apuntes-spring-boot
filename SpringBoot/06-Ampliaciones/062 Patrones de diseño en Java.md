[Índice de Spring Boot](../index.md) · [Siguiente: principios SOLID](063%20Principios%20SOLID%20en%20Java.md)

Un **patrón de diseño** describe una forma habitual de resolver un problema de diseño que se repite. La utilidad del patrón depende del cambio que se espera en el programa.

| Familia | Patrón | Problema que ayuda a resolver |
| --- | --- | --- |
| Creación | Factory Method | Dejar que una subclase decida qué implementación crear dentro de un proceso común. |
| Creación | Builder | Construir paso a paso un objeto con varias opciones. |
| Estructura | Adapter | Adaptar la interfaz de un código existente al contrato que necesita el programa. |
| Estructura | Decorator | Añadir un comportamiento envolviendo un objeto sin cambiar el contrato. |
| Comportamiento | Strategy | Sustituir una regla o un algoritmo sin reescribir la clase que lo utiliza. |
| Comportamiento | Observer | Notificar un cambio a los componentes suscritos. |

Los patrones de diseño anteriores resuelven problemas en el código. Una arquitectura en capas organiza responsabilidades a escala de una aplicación. En el [catálogo en memoria](../00-Fundamentos/003%20Aplicaci%C3%B3n%20de%20ejemplo.md), las capas separan el acceso a datos, las reglas y la presentación.

## Ejemplo. Elegir la regla de entrega con Strategy

Una tienda permite recoger un producto en el punto de venta o enviarlo mediante mensajería. Cada opción calcula su propio coste. La clase que prepara el importe recibe la regla como parámetro del constructor.

```java
import java.math.BigDecimal;

interface ReglaEntrega {
    BigDecimal coste(int unidades);
}

class RecogidaEnCentro implements ReglaEntrega {
    public BigDecimal coste(int unidades) {
        return BigDecimal.ZERO;
    }
}

class Mensajeria implements ReglaEntrega {
    public BigDecimal coste(int unidades) {
        return new BigDecimal("2.50").multiply(BigDecimal.valueOf(unidades));
    }
}

class ServicioEntrega {
    private final ReglaEntrega regla;

    ServicioEntrega(ReglaEntrega regla) {
        this.regla = regla;
    }

    BigDecimal calcularCoste(int unidades) {
        if (unidades < 1) {
            throw new IllegalArgumentException("Debe haber al menos una unidad");
        }
        return regla.coste(unidades);
    }
}
```

`new ServicioEntrega(new Mensajeria()).calcularCoste(2)` devuelve `5.00`. Si se usa `RecogidaEnCentro`, se obtiene cero. Una nueva modalidad de entrega se incorpora como otra implementación de `ReglaEntrega`.

```mermaid
flowchart LR
    S["ServicioEntrega"] --> R["ReglaEntrega"]
    A["RecogidaEnCentro"] -. "implementa" .-> R
    B["Mensajería"] -. "implementa" .-> R
```

**Actividad.** Se añade una regla que aplica envío gratuito a partir de tres unidades. Se comprueban los casos de dos y tres unidades.
