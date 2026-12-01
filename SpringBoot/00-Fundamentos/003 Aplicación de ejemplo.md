[Índice de Spring Boot](../index.md) · [Siguiente: Beans](004%20Beans.md)

Una aplicación en capas agrupa sus clases por responsabilidades. El nombre del paquete ayuda a localizar cada pieza al leer el proyecto. Las anotaciones de Spring identifican el papel de algunas clases y permiten que se detecten como componentes cuando sus paquetes se escanean.

## El paquete `controller`

El **controlador** es el punto de entrada de una operación. Recibe los datos, delega el trabajo en un servicio y prepara la respuesta. La anotación **`@Controller`** identifica una clase de presentación en Spring. El controlador coordina la entrada y la salida. Las decisiones del caso de uso corresponden al servicio.

## El paquete `service`

El **servicio** ejecuta un caso de uso y aplica sus reglas. Decide qué pasos hacen falta, qué datos se consultan y cómo se resuelven situaciones como la ausencia de un dato. La anotación **`@Service`** identifica una clase de servicio para Spring.

## El paquete `repository`

El **repositorio** reúne las operaciones con las que se obtienen o guardan datos. Una interfaz puede declarar operaciones como buscar por identificador, mientras que una clase concreta decide dónde y cómo se realiza la búsqueda. La anotación **`@Repository`** identifica una implementación de acceso a datos para Spring. Una colección en memoria basta para practicar esa responsabilidad.

## El paquete `model`

El **modelo** reúne los tipos que representan los conceptos del problema. Una **entidad del modelo** tiene identidad propia. Si cambian sus propiedades, sigue representando el mismo objeto del dominio mientras conserve esa identidad. En este nivel, una entidad del modelo se puede representar con una clase o un record de Java. La anotación de persistencia `@Entity` se estudiará en el bloque de SQL.

El paquete indica **dónde está la clase**. La anotación indica **qué papel reconoce Spring**. El [apartado de beans](004%20Beans.md) explica cómo incorpora Spring los componentes al contenedor.

## Otros paquetes de la arquitectura básica

| Paquete | Responsabilidad | Ejemplo |
| --- | --- | --- |
| `dto` | Define qué datos entran o salen en una operación. | `ProductoResumen` contiene el nombre y la disponibilidad. |
| `mapper` | Transforma los datos entre tipos de la aplicación. | `ProductoMapper` convierte un producto en su resumen. |
| `exception` | Agrupa excepciones propias cuando el proyecto necesita compartirlas entre varios casos de uso. | `ProductoNoEncontradoException`. En una práctica pequeña también puede permanecer junto al servicio que la usa. |
| `config` | Agrupa clases que ajustan o registran componentes de Spring. | Una clase `@Configuration` puede declarar un objeto mediante `@Bean`. |

Estos paquetes se incorporan cuando hay código con esa responsabilidad. `src/main/resources` contiene recursos como configuración, plantillas y archivos estáticos. `src/test/java` es la raíz del código de pruebas. Ambas son **carpetas del proyecto**, mientras que `controller` y `service` son **paquetes Java** bajo `src/main/java`. Los [DTO y mapeadores](006%20DTO%20y%20mapeadores.md) y las [excepciones](007%20Gesti%C3%B3n%20de%20excepciones.md) se desarrollan después del caso básico.

## Caso práctico. Catálogo de productos en memoria

El catálogo responde a una pregunta concreta: **¿cuántos cuadernos quedan?** El controlador recibe el identificador. El servicio pide el producto al repositorio y obtiene sus existencias. El repositorio busca en una colección. El modelo contiene los datos de cada producto.

```mermaid
flowchart LR
    Entrada["Consulta: producto 1"] --> C["Controller<br/>Prepara la respuesta"]
    C --> S["Service<br/>Aplica la regla de negocio"]
    S --> R["Repository<br/>Busca el producto"]
    R --> M[("Productos en memoria")]
    M -. "Producto: Cuaderno, 3 unidades" .-> R
    R -. "Producto encontrado" .-> S
    S -. "3 unidades" .-> C
```

Los fragmentos muestran las anotaciones de Spring que usa el proyecto del catálogo. En el [apartado de inyección](005%20Inyecci%C3%B3n%20de%20dependencias.md#después-con-spring) se ejecuta la consulta con estas mismas clases.

## El modelo

```java
package es.iesteis.catalogo.model;

public record Producto(long id, String nombre, int existencias) {}
```

## El repositorio

La interfaz define la operación disponible. La implementación determina dónde buscar. Un `Optional<Producto>` expresa que el producto puede estar ausente.

```java
package es.iesteis.catalogo.repository;

import es.iesteis.catalogo.model.Producto;
import java.util.Optional;

public interface ProductoRepository {
    Optional<Producto> buscarPorId(long id);
}
```

```java
package es.iesteis.catalogo.repository;

import es.iesteis.catalogo.model.Producto;
import java.util.Map;
import java.util.Optional;
import org.springframework.stereotype.Repository;

@Repository
public class ProductoRepositoryMemoria implements ProductoRepository {
    private final Map<Long, Producto> productos =
        Map.of(1L, new Producto(1L, "Cuaderno", 3));

    @Override
    public Optional<Producto> buscarPorId(long id) {
        return Optional.ofNullable(productos.get(id));
    }
}
```

## El servicio

El servicio usa la interfaz del repositorio. Si la búsqueda no devuelve un producto, el servicio señala el problema. La decisión de qué hacer ante la ausencia pertenece al caso de uso.

```java
package es.iesteis.catalogo.service;

import es.iesteis.catalogo.model.Producto;
import es.iesteis.catalogo.repository.ProductoRepository;
import org.springframework.stereotype.Service;

@Service
public class ProductoService {
    private final ProductoRepository repositorio;

    public ProductoService(ProductoRepository repositorio) {
        this.repositorio = repositorio;
    }

    public int consultarStock(long id) {
        return repositorio.buscarPorId(id)
            .map(Producto::existencias)
            .orElseThrow(() -> new IllegalArgumentException("Producto desconocido: " + id));
    }
}
```

## El controlador

El controlador delega la consulta y convierte el resultado en un mensaje. Para seguir el ejemplo basta con llamar a su método desde Java.

```java
package es.iesteis.catalogo.controller;

import es.iesteis.catalogo.service.ProductoService;
import org.springframework.stereotype.Controller;

@Controller
public class ProductoController {
    private final ProductoService servicio;

    public ProductoController(ProductoService servicio) {
        this.servicio = servicio;
    }

    public String mostrarStock(long id) {
        return "Unidades disponibles: " + servicio.consultarStock(id);
    }
}
```

**Actividad.** ¿En qué clase se cambiaría el texto «Unidades disponibles»? ¿Dónde se añadiría otro producto de ejemplo? ¿Qué clase decide qué ocurre cuando el identificador no existe? El [ensamblaje del ejemplo](005%20Inyecci%C3%B3n%20de%20dependencias.md#primero-con-java) permite comprobar las respuestas.

## Probar el catálogo de productos

[Repositorio del catálogo de productos en GitHub](https://github.com/cristinagom/catalogo-productos)

El proyecto incluye el ejemplo en memoria de este capítulo y el catálogo web. Para probar la versión web, se clona el repositorio y se arranca la aplicación con el **JDK 25** instalado.

```sh
git clone https://github.com/cristinagom/catalogo-productos.git
cd catalogo-productos
./mvnw -pl catalogo spring-boot:run -Dspring-boot.run.profiles=dev
```

En Windows se usa `.\mvnw.cmd` en lugar de `./mvnw`. Cuando termine el arranque, se puede [abrir el catálogo en el navegador](http://localhost:8080/productos) y probar el listado, la búsqueda y el alta de productos. El perfil `dev` carga datos de ejemplo en H2, que se ejecuta en memoria.
