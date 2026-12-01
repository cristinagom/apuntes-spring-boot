[Índice de Spring Boot](../index.md) · [Anterior: Beans](004%20Beans.md)

En el [catálogo en memoria](003%20Aplicaci%C3%B3n%20de%20ejemplo.md), `ProductoService` necesita un objeto que implemente `ProductoRepository`. Esa necesidad se declara en el constructor. El servicio guarda el repositorio que recibe y lo utiliza para consultar productos.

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
package es.iesteis.catalogo;

import es.iesteis.catalogo.controller.ProductoController;
import es.iesteis.catalogo.repository.ProductoRepositoryMemoria;
import es.iesteis.catalogo.service.ProductoService;

public class DemoCatalogo {
    public static void main(String[] args) {
        var repositorio = new ProductoRepositoryMemoria();
        var servicio = new ProductoService(repositorio);
        var controlador = new ProductoController(servicio);

        System.out.println(controlador.mostrarStock(1L));
    }
}
```

El resultado es `Unidades disponibles: 3`. El servicio conoce el contrato `ProductoRepository`. Si se sustituye el repositorio por otro que simule un producto con cero unidades, la misma clase permite probar ese caso.

## Después con Spring

Para ejecutar la misma consulta a través de Spring, se añade `@Repository` a la clase concreta del repositorio, `@Service` a `ProductoService` y `@Controller` a `ProductoController`. Cada anotación se importa desde `org.springframework.stereotype`. Se conservan los constructores de las clases anteriores.

Con Spring en las dependencias del proyecto, la siguiente clase abre un contexto local que escanea el paquete del catálogo. La consulta sigue siendo una llamada Java.

```java
package es.iesteis.catalogo;

import es.iesteis.catalogo.controller.ProductoController;
import org.springframework.context.annotation.AnnotationConfigApplicationContext;

public class DemoCatalogoSpring {
    public static void main(String[] args) {
        try (var contexto = new AnnotationConfigApplicationContext("es.iesteis.catalogo")) {
            var controlador = contexto.getBean(ProductoController.class);
            System.out.println(controlador.mostrarStock(1L));
        }
    }
}
```

Spring detecta las tres clases. Para crear el servicio, busca un bean que implemente `ProductoRepository` y lo entrega al constructor. Para crear el controlador, entrega el servicio. **Cuando una clase gestionada tiene un único constructor, Spring lo utiliza aunque no esté anotado con `@Autowired`.** Si existen varios constructores, `@Autowired` puede señalar cuál debe utilizarse.

## Qué facilita el constructor

Los parámetros muestran de qué depende cada clase. Las referencias a los colaboradores se pueden guardar en campos `private final`. Una prueba también puede construir el servicio por su cuenta y pasarle un repositorio de prueba.

**Actividad.** Se puede repetir la consulta para el identificador `99` y localizar la clase que decide el resultado. Después, se puede retirar temporalmente `@Repository` del ejemplo con Spring y observar qué dependencia queda sin resolver al iniciar el contexto.
