[Índice de Spring Boot](../index.md)

Elige la prueba según el comportamiento que quieres demostrar. Una llamada Java comprueba el resultado del servicio. MockMvc comprueba cómo se traduce una petición en parámetros, validación, vista o JSON. Una prueba de JPA comprueba consultas y mapeos contra una base de datos.

| Pregunta | Herramienta |
| --- | --- |
| ¿Qué devuelve el saludo para un nombre con espacios? | JUnit, sin contexto Spring |
| ¿Un nombre vacío provoca un 400 y evita la llamada al servicio? | `@WebMvcTest` y MockMvc |
| ¿La búsqueda encuentra un nombre ignorando mayúsculas? | `@DataJpaTest` |
| ¿Funcionan juntas todas las capas? | `@SpringBootTest` |
| ¿La consulta funciona en el mismo motor que se usará en despliegue? | Una base de pruebas del mismo motor, por ejemplo con Testcontainers |

En el POM añade con ámbito `test` los starters `spring-boot-starter-webmvc-test` y `spring-boot-starter-data-jpa-test` para las capas correspondientes. Aportan transitivamente el soporte general de pruebas.

## Una prueba unitaria

Una **prueba unitaria** comprueba una unidad de comportamiento de forma aislada. En una estructura habitual primero se preparan los datos, después se llama al método y finalmente se comprueba el resultado. Una dependencia puede sustituirse por un objeto sencillo que devuelva datos conocidos. En el catálogo en memoria, la interfaz `ProductRepository` permite hacerlo con una lambda. El ejemplo utiliza la excepción específica del [capítulo de Fundamentos](../00-Fundamentos/007%20Gesti%C3%B3n%20de%20excepciones.md).

```java
package es.iesteis.catalog.service;

import es.iesteis.catalog.repository.ProductRepository;
import java.util.Optional;
import org.junit.jupiter.api.Test;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

class ProductServiceTest {
    @Test
    void reportsMissingProduct() {
        ProductRepository empty = id -> Optional.empty();
        var service = new ProductService(empty);

        assertThatThrownBy(() -> service.findStock(99L))
            .isInstanceOf(ProductNotFoundException.class)
            .hasMessage("Product not found 99");
    }
}
```

La misma idea se aplica al servicio de saludo, que se prueba directamente con un valor conocido.

```java
package es.iesteis.inventory.service;

import org.junit.jupiter.api.Test;
import static org.assertj.core.api.Assertions.assertThat;

class GreetingServiceTest {
    @Test
    void trimsName() {
        var service = new GreetingService();
        assertThat(service.greet(" Leia ")).isEqualTo("Hello, Leia");
    }
}
```

## Una prueba MVC

Guarda el test junto al paquete de los controladores, bajo `src/test/java`. `@MockitoBean` registra el simulacro que recibirá el constructor del controlador. En Spring Boot 4 se utiliza esta anotación de Spring Framework en lugar de la antigua `@MockBean`. Para que JUnit pueda resolver el constructor del test, `@TestConstructor` habilita la inyección de sus parámetros.

```java
package es.iesteis.inventory.controller;

import es.iesteis.inventory.config.SecurityConfig;
import es.iesteis.inventory.service.CatalogService;
import org.junit.jupiter.api.Test;
import org.springframework.boot.webmvc.test.autoconfigure.WebMvcTest;
import org.springframework.context.annotation.Import;
import org.springframework.test.context.TestConstructor;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;
import static org.mockito.Mockito.verifyNoInteractions;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.csrf;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.user;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

@WebMvcTest(ProductApi.class)
@Import(SecurityConfig.class)
@TestConstructor(autowireMode = TestConstructor.AutowireMode.ALL)
class ProductApiTest {
    private final MockMvc mvc;

    @MockitoBean
    private CatalogService catalog;

    ProductApiTest(MockMvc mvc) {
        this.mvc = mvc;
    }

    @Test
    void rejectsBlankNameBeforeCallingService() throws Exception {
        mvc.perform(post("/api/products").with(user("editor").roles("EDITOR")).with(csrf())
            .contentType("application/json")
            .content("""
                {"name":"","brand":"North Paper"}
                """))
            .andExpect(status().isBadRequest());
        verifyNoInteractions(catalog);
    }
}
```

La prueba usa `user` y `csrf()` para simular una petición autorizada del editor. Así la petición llega al controlador y el estado 400 comprueba la validación del formulario JSON. El campo `@MockitoBean` configura el contexto de la prueba. En la aplicación, `ProductApi` sigue recibiendo el servicio por constructor. Ejecuta `./mvnw test` desde la raíz.

**Práctica.** Añade una prueba de formulario que envíe un nombre vacío y compruebe la vista `greeting-form` y el error del atributo `greetingForm`. Para JPA, guarda dos productos y comprueba que la consulta por nombre recupera solo el esperado.

El siguiente apartado explica las [pruebas de integración](042%20Pruebas%20de%20integraci%C3%B3n.md). El formulario se comprueba desde un navegador en [pruebas de extremo a extremo](043%20Pruebas%20de%20extremo%20a%20extremo.md).
