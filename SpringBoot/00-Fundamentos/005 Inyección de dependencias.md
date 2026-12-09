[Índice de Spring Boot](../index.md) · [Anterior: Beans](004%20Beans.md)

En el [catálogo en memoria](003%20Aplicaci%C3%B3n%20de%20ejemplo.md), `ProductService` necesita un objeto que implemente `ProductRepository`. Esa necesidad se declara en el constructor. El servicio guarda el repositorio que recibe y lo utiliza para consultar productos.

- **Inyección de dependencias (DI).** Un objeto recibe desde fuera los colaboradores que necesita. En este ejemplo, el repositorio se pasa al constructor del servicio.
- **Inversión de control (IoC).** El control sobre la creación y conexión de los componentes se delega al contenedor de Spring. El contenedor elige los beans y los pasa a los constructores.

```mermaid
flowchart LR
    subgraph Java["Ensamblaje manual"]
        Main["Método main"] -->|"Construye y conecta"| Uno["Repositorio → Servicio → Controlador"]
    end
    subgraph Spring["Ensamblaje con Spring"]
        Ctx["ApplicationContext"] -->|"Localiza y conecta los beans"| Dos["Repositorio → Servicio → Controlador"]
    end
```

En los dos casos la lógica del catálogo es la misma. Lo que cambia es **quién suministra las dependencias**.

## Primero con Java

Esta clase puede ejecutarse junto con las clases de [Aplicación de ejemplo](003%20Aplicaci%C3%B3n%20de%20ejemplo.md). El método `main` conecta los objetos por orden y llama al controlador.

```java
package es.iesteis.catalog;

import es.iesteis.catalog.controller.ProductController;
import es.iesteis.catalog.repository.InMemoryProductRepository;
import es.iesteis.catalog.service.ProductService;

public class CatalogDemo {
    public static void main(String[] args) {
        var repository = new InMemoryProductRepository();
        var service = new ProductService(repository);
        var controller = new ProductController(service);

        System.out.println(controller.showStock(1L));
    }
}
```

El resultado es `Units available: 3`. El servicio conoce el contrato `ProductRepository`. Si se sustituye el repositorio por otro que simule un producto con cero unidades, la misma clase permite probar ese caso.

## Después con Spring

El ejemplo reutiliza las clases anotadas del catálogo. La siguiente clase abre un contexto de Spring y escanea los paquetes del controlador, del servicio y del repositorio. La consulta se realiza desde Java.

```java
package es.iesteis.catalog;

import es.iesteis.catalog.controller.ProductController;
import org.springframework.context.annotation.AnnotationConfigApplicationContext;

public class SpringCatalogDemo {
    public static void main(String[] args) {
        try (var context = new AnnotationConfigApplicationContext(
                "es.iesteis.catalog.controller",
                "es.iesteis.catalog.service",
                "es.iesteis.catalog.repository")) {
            var controller = context.getBean(ProductController.class);
            System.out.println(controller.showStock(1L));
        }
    }
}
```

Spring detecta las tres clases. Para crear el servicio, busca un bean que implemente `ProductRepository` y lo entrega al constructor. Para crear el controlador, entrega el servicio. **Cuando una clase gestionada tiene un único constructor, Spring lo utiliza aunque no esté anotado con `@Autowired`.** Si existen varios constructores, `@Autowired` puede señalar cuál debe utilizarse.

## Qué facilita el constructor

Los parámetros muestran de qué depende cada clase. Las referencias a los colaboradores se pueden guardar en campos `private final`. Una prueba también puede construir el servicio por su cuenta y pasarle un repositorio de prueba.

**Actividad.** Se puede repetir la consulta para el identificador `99` y localizar la clase que decide el resultado. Después, se puede retirar temporalmente `@Repository` del ejemplo con Spring y observar qué dependencia queda sin resolver al iniciar el contexto.
