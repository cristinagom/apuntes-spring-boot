[Índice de Spring Boot](../index.md) · [Pruebas en una aplicación Spring Boot](../04-Pruebas/041%20Pruebas%20unitarias%20y%20MVC.md)

Una prueba automatizada expresa qué resultado se espera de un comportamiento. Si la prueba se estructura en **preparar**, **ejecutar** y **comprobar**, es más fácil leer qué condición se está verificando. En un proyecto Java con Maven, el código principal se encuentra en `src/main/java` y las pruebas en `src/test/java`. En las prácticas se ejecutan con `./mvnw test`.

## Ejemplo con JUnit Jupiter

La clase de prueba pertenece al mismo paquete que el ejemplo de [Strategy](072%20Patrones%20de%20dise%C3%B1o%20en%20Java.md). El primer caso comprueba un resultado. El segundo verifica una excepción.

```java
import java.math.BigDecimal;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

class DeliveryServiceTest {
    @Test
    void calculatesCostForTwoUnits() {
        var service = new DeliveryService(new CourierDelivery());

        var cost = service.calculateCost(2);

        assertEquals(new BigDecimal("5.00"), cost);
    }

    @Test
    void rejectsNonPositiveQuantity() {
        var service = new DeliveryService(new StorePickup());

        assertThrows(IllegalArgumentException.class, () -> service.calculateCost(0));
    }
}
```

En este caso `new BigDecimal("5.00")` conserva la escala esperada. Si el contrato exige solo equivalencia numérica, conviene comparar mediante `compareTo`.

## Dobles de prueba

| Doble | Cuándo se utiliza |
| --- | --- |
| Stub | Devuelve un resultado preparado para el escenario. |
| Fake | Tiene una implementación funcional simplificada, como un repositorio en memoria. |
| Mock | Permite comprobar que se produjo una interacción concreta con una dependencia. |

Una lambda como `DeliveryRule freeDelivery = quantity -> BigDecimal.ZERO` sirve de stub. Un mock de Mockito puede ser útil si el comportamiento exige, por ejemplo, emitir una notificación una sola vez. Para comprobar un cálculo suele bastar con verificar el resultado observable. Conviene mantener reales el código y la regla que se quieren comprobar.

## Elegir qué comprobar

Para una regla se utiliza una prueba unitaria con casos normales, límites y errores. Para verificar que piezas distintas colaboran, se diseña una prueba de [integración](../04-Pruebas/042%20Pruebas%20de%20integraci%C3%B3n.md). Para verificar un recorrido completo desde el punto de vista de quien usa la aplicación, se emplea una prueba de [extremo a extremo](../04-Pruebas/043%20Pruebas%20de%20extremo%20a%20extremo.md).

**Actividad.** Se prueba una regla de envío con un mínimo de tres unidades, comprobando dos y tres. Los nombres de las pruebas deben indicar qué condición activa cada resultado.
