[Índice de Spring Boot](../index.md) · [Siguiente: anatomía y configuración](002%20Arquitectura%20de%20un%20proyecto%20Spring%20Boot.md)

## ¿Qué es Spring Framework?

**Spring Framework** es un framework de código abierto para desarrollar aplicaciones en la plataforma Java. Proporciona un contenedor para gestionar componentes y módulos para tareas como atender peticiones HTTP, acceder a datos, gestionar transacciones y realizar pruebas.

## Spring Core

En estos apuntes, **Spring Core** se refiere al núcleo de Spring Framework y a su contenedor de componentes. El artefacto `spring-core` aporta utilidades internas. El contenedor se apoya también en `spring-beans` y `spring-context`. El `ApplicationContext` reúne la configuración y gestiona los componentes de la aplicación, llamados [beans](004%20Beans%20y%20contenedor.md).

La **inversión de control** consiste en delegar en el contenedor la creación y la conexión de esos componentes. La **inyección de dependencias** es el mecanismo que permite suministrarles sus colaboradores. En el catálogo, el contenedor entrega el servicio al controlador a través de su constructor. Si la clase tiene un único constructor, Spring lo utiliza automáticamente y `@Autowired` se puede omitir. [Inyección por constructor](005%20Inyecci%C3%B3n%20de%20dependencias.md).

### Piezas del ecosistema que utiliza el temario

| Necesidad | Tecnología | Papel en la aplicación |
| --- | --- | --- |
| Atender peticiones web | [Spring MVC](../01-Web/010%20Spring%20MVC%20y%20datos%20de%20la%20petici%C3%B3n.md) | Dirige las peticiones HTTP al controlador y permite devolver vistas HTML o datos de una API REST. Forma parte de Spring Framework. |
| Guardar y consultar datos | [Spring Data JPA](../02-SQL/021%20Spring%20Data%20JPA%20y%20SQL.md) y [Spring Data MongoDB](../04-NoSQL/041%20MongoDB%20con%20Spring%20Data.md) | Proporcionan repositorios para una base relacional y una base documental, respectivamente. Son proyectos de Spring Data. |
| Aplicar autenticación y autorización | [Spring Security](../06-Ampliaciones/061%20Spring%20Security%20y%20GraphQL.md) | Permite identificar a los usuarios y controlar el acceso a las operaciones. |
| Comprobar el comportamiento | [Soporte de pruebas de Spring y Spring Boot](../03-Pruebas/031%20Pruebas%20unitarias%20y%20MVC.md) | Permite probar los controladores y ejecutar pruebas que cargan componentes de la aplicación. |

El término **DAO** (*Data Access Object*) designa un patrón para encapsular el acceso a datos. En el catálogo, esa responsabilidad recae en la [capa de repositorios](003%20Capas%20y%20modelo.md). Al incorporar una base de datos, Spring Data puede generar la implementación de las interfaces de repositorio que declara la aplicación.

**Spring AOP** sigue formando parte de Spring Framework. Por ejemplo, con la configuración habitual por proxies, Spring puede iniciar y cerrar una transacción al invocar un método anotado con `@Transactional` desde otro componente. El catálogo puede usar esa anotación sin tener que escribir aspectos propios.

```mermaid
flowchart TD
    Boot["Spring Boot<br/>Arranque y autoconfiguración"] --> Core["Contenedor de Spring Framework<br/>Beans e inyección"]
    Core --> Controlador["Controlador<br/>Spring MVC"]
    Core --> Servicio["Servicio<br/>Reglas del catálogo"]
    Core --> Repositorio["Repositorio<br/>Spring Data al añadir persistencia"]
    Controlador --> Servicio
    Servicio --> Repositorio
```

## ¿Qué es Spring Boot?

**Spring Boot** se apoya en Spring Framework y simplifica la configuración, el arranque y el empaquetado. Una aplicación web del catálogo se puede distribuir como un JAR ejecutable. Con el starter de Spring MVC, Tomcat se incorpora por defecto y arranca con la aplicación al ejecutar `java -jar`. Una aplicación de consola también puede usar Spring Boot y ejecutarse sin servidor HTTP.

## ¿Qué añade Spring Boot?

| Pieza                         | Función en el proyecto                                                                  |
| ----------------------------- | --------------------------------------------------------------------------------------- |
| Starters                      | Agrupan las dependencias de una función.                                                |
| Autoconfiguración             | Prepara componentes según las dependencias, las propiedades y los beans disponibles.    |
| Valores por defecto           | Dan un punto de partida. La configuración permite cambiar valores como el puerto.       |
| Servidor embebido             | El proyecto web inicia Tomcat junto con la aplicación.                                  |
| Actuator y soporte de pruebas | Actuator permite consultar el estado de la aplicación. Las herramientas de prueba permiten verificar su comportamiento. |

Es muy sencillo crear aplicaciones de Spring Boot desde cero usando la web [Spring Initializr](https://start.spring.io/). La herramienta genera un ZIP con la estructura inicial del proyecto y el POM configurado según los metadatos y las dependencias seleccionadas. IntelliJ también permite generar un proyecto con Spring Initializr.

Una vez descomprimido el ZIP, el proyecto se abre en el IDE. Los comandos se ejecutan desde la raíz y sirven para comprobar que la terminal y Maven utilizan el JDK previsto y para arrancar la aplicación. En Windows, el script equivalente es `mvnw.cmd`.

```shell
java -version
./mvnw -version
./mvnw spring-boot:run
```

## Nuestro primer proyecto Spring Boot

La [aplicación de ejemplo Spring Boot Saludos](https://github.com/cristinagom/spring-boot-saludos) usa **Spring Boot 4.2.0 y Java 25**. El repositorio incluye Maven Wrapper. Desde la raíz se inicia con `./mvnw spring-boot:run` y se comprueban las siguientes rutas en el navegador.

| Ruta | Resultado |
| --- | --- |
| [Inicio](http://localhost:8080/) | Texto `Hello World`. |
| [Saludo a Leia](http://localhost:8080/saludo/Leia) | Texto plano `Hola Leia`. |
| [Saludo a Leia con plantilla](http://localhost:8080/saludoplantilla/Leia) | Página HTML de Thymeleaf con `Saludo: Hola Leia`. |
| [Formulario de saludo](http://localhost:8080/saludoform) | Nombre y edad con validación en el servidor. |

Las pruebas del proyecto se ejecutan con `./mvnw test`.

### Requisitos para clase

El proyecto de clase usa **Spring Boot 4.2.0 y JDK 25**. Spring Boot 4.2 requiere como mínimo Java 17 y el proyecto está configurado para compilar con Java 25. **Maven Wrapper** ejecuta la versión de Maven indicada por el proyecto y la descarga en el primer uso si hace falta.
