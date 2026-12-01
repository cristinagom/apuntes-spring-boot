[Índice de Spring Boot](../index.md) · [Anterior: Aplicación de ejemplo](003%20Aplicaci%C3%B3n%20de%20ejemplo.md) · [Siguiente: inyección de dependencias](005%20Inyecci%C3%B3n%20de%20dependencias.md)

Un **bean** es un objeto que gestiona el contenedor de Spring. Una clase describe cómo es un objeto. El contenedor, representado habitualmente por un `ApplicationContext`, registra cómo crear los beans y se ocupa de su creación, configuración y ciclo de vida.

En el [catálogo de productos](003%20Aplicaci%C3%B3n%20de%20ejemplo.md), el servicio y el repositorio son colaboradores de la aplicación. Sus instancias pueden registrarse como beans. Los productos del catálogo son datos. Cada instancia de `Producto` se crea según las necesidades del catálogo.

```mermaid
flowchart LR
    Clases["Clases detectadas<br/>por el escaneo"] --> Contexto
    Config["Métodos @Bean<br/>de configuración"] --> Contexto
    subgraph Spring["Contenedor de Spring"]
        Contexto["ApplicationContext"] --> C["Bean ProductoController"]
        Contexto --> S["Bean ProductoService"]
        Contexto --> R["Bean ProductoRepositoryMemoria"]
    end
    R --> Datos["Datos: Cuaderno, 3 unidades"]
```

## Cómo se registra un bean

Una forma habitual es marcar una clase con una anotación que indique su papel. Cuando esa clase está dentro de los paquetes que Spring escanea, el contenedor puede registrarla. En el [apartado de anatomía](002%20Arquitectura%20de%20un%20proyecto%20Spring%20Boot.md#la-clase-principal-y-el-arranque) se explica desde dónde empieza el escaneo.

| Anotación | Qué indica | En el catálogo |
| --- | --- | --- |
| `@Component` | Componente genérico gestionado por Spring. | Útil cuando una clase colaboradora carece de un papel más específico. |
| `@Controller` | Componente de presentación. | Se coloca en la clase `ProductoController`. |
| `@Service` | Componente con lógica de negocio. | Se coloca en `ProductoService`. |
| `@Repository` | Componente de acceso a datos. | Se coloca en la clase concreta `ProductoRepositoryMemoria`. |

Las tres últimas son especializaciones de `@Component`. Las anotaciones pertenecen al paquete `org.springframework.stereotype`.

Otra forma consiste en declarar un método `@Bean` en una clase `@Configuration`. El objeto devuelto queda bajo la gestión de Spring. Por ejemplo, este método registra el repositorio en memoria de forma explícita.

```java
@Bean
ProductoRepository productos() {
    return new ProductoRepositoryMemoria();
}
```

Este método es una alternativa al escaneo de `ProductoRepositoryMemoria`. En la práctica siguiente se usa el escaneo para las tres clases.

## Cuántas instancias gestiona Spring

El ámbito habitual es **singleton**. El contenedor comparte una instancia por definición de bean. Por ejemplo, el mismo servicio puede atender varias consultas. Los datos temporales de cada consulta permanecen en variables locales o en parámetros.

**Actividad.** La expresión `new Producto(2L, "Lápiz", 10)` crea un objeto. ¿Por qué ese objeto no pasa automáticamente al contenedor? ¿Qué diferencia hay con el valor que devuelve un método `@Bean`?
