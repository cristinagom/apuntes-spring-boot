[Índice de Spring Boot](../index.md) · [Pruebas unitarias y MVC](031%20Pruebas%20unitarias%20y%20MVC.md) · [Siguiente: pruebas de extremo a extremo](033%20Pruebas%20de%20extremo%20a%20extremo.md)

Una prueba de integración comprueba que varias piezas funcionan juntas. Una prueba del repositorio, por ejemplo, ejecuta el método Java, el mapeo de Hibernate y la consulta contra una base de datos. Así puede descubrir un nombre de propiedad mal escrito o un mapeo incorrecto que un repositorio simulado no detectaría.

| Alcance | Piezas reales | Qué permite comprobar |
| --- | --- | --- |
| `@WebMvcTest` con MockMvc | Mecanismo MVC y controlador seleccionado. Los servicios pueden sustituirse por dobles. | Rutas, parámetros, validación y respuestas sin abrir un puerto. |
| `@DataJpaTest` | Entidades, repositorios, proveedor JPA y base de pruebas. | Mapeo, consultas y restricciones. |
| `@SpringBootTest` | Contexto completo de la aplicación. | Configuración y colaboración entre varias capas. |

## Probar una consulta del catálogo

Este ejemplo usa `Producto` y `ProductoRepository` del [capítulo de JPA](../02-SQL/021%20Spring%20Data%20JPA%20y%20SQL.md). Se coloca en `src/test/java/es/iesteis/inventario/repository/ProductoRepositoryTest.java`. El proyecto necesita `spring-boot-starter-data-jpa-test` con ámbito `test` y H2 disponible al ejecutar las pruebas.

```java
package es.iesteis.inventario.repository;

import es.iesteis.inventario.model.Producto;
import org.junit.jupiter.api.Test;
import org.springframework.boot.data.jpa.test.autoconfigure.DataJpaTest;
import org.springframework.test.context.TestConstructor;
import static org.assertj.core.api.Assertions.assertThat;

@DataJpaTest
@TestConstructor(autowireMode = TestConstructor.AutowireMode.ALL)
class ProductoRepositoryTest {
    private final ProductoRepository productos;

    ProductoRepositoryTest(ProductoRepository productos) {
        this.productos = productos;
    }

    @Test
    void filtraPorNombreSinDistinguirMayusculas() {
        productos.saveAndFlush(new Producto("Cuaderno A5", "Papel Norte"));
        productos.saveAndFlush(new Producto("Bolígrafo azul", "Trazo Sur"));

        var resultado = productos.findByNombreContainingIgnoreCaseOrderByNombreAsc("CUADERNO");

        assertThat(resultado).extracting(Producto::getNombre)
            .containsExactly("Cuaderno A5");
    }
}
```

`saveAndFlush` fuerza la sincronización con la base para que los errores de persistencia aparezcan durante la prueba. Cada prueba con `@DataJpaTest` se ejecuta en una transacción que se revierte de forma predeterminada. H2 permite una comprobación rápida. Las consultas nativas, migraciones o reglas propias del motor de producción necesitan una prueba con ese mismo motor, por ejemplo mediante Testcontainers.

**Actividad.** Se amplía el conjunto con dos nombres que contengan «cuaderno» y se comprueba el orden. Después se elige una diferencia que podría importar al pasar de H2 a PostgreSQL, como la comparación de texto o una función SQL.
