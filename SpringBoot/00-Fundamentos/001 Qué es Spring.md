[Índice de Spring Boot](../index.md) · [Siguiente: anatomía y configuración](002%20Arquitectura%20de%20un%20proyecto%20Spring%20Boot.md)

## ¿Qué es Spring Framework?

Spring es un framework de código abierto para la creación de aplicaciones empresariales Java, con soporte también para Groovy y Kotlin. Tiene una estructura modular y una gran flexibilidad para implementar diferentes tipos de arquitecturas según las necesidades de la aplicación.

Fue escrito inicialmente por Rod Johnson y lanzado por primera vez en junio de 2003 bajo licencia Apache 2.0, siendo una plataforma Java de código abierto. Se ha convertido desde entonces en el framework más popular para Java empresarial, permitiendo crear código de alto rendimiento, liviano y reutilizable.

El ecosistema Spring permite desarrollar aplicaciones de línea de comandos o de escritorio, webs tradicionales, aplicaciones reactivas y microservicios. Según el proyecto, puedes acceder a datos con JDBC y SQL, usar un ORM con JPA o trabajar con una base NoSQL. También puedes incorporar autenticación y autorización mediante Spring Security, con mecanismos como OAuth 2.0, tokens JWT o integración con LDAP, según las necesidades. Las aplicaciones pueden ejecutarse en un equipo local, en contenedores o en la nube.

La **inversión de control** permite a Spring gestionar los objetos de la aplicación, llamados *beans*. La **inyección de dependencias** permite que esos objetos reciban los colaboradores que necesitan. En nuestro ejemplo, el controlador recibirá el servicio por constructor. Spring usa automáticamente ese constructor cuando es el único, de modo que podemos omitir `@Autowired`. [Ejemplo de inyección por constructor](005%20Inyecci%C3%B3n%20de%20dependencias.md).

Spring posee diversos módulos que se pueden agregar a las aplicaciones Java. Cada desarrollador agrega los módulos que necesite.

## Spring Core

**Spring Core** es el núcleo de Spring, es el **único módulo que tenemos que agregar para que Spring funcione**.

Spring Core contiene:

- la **DI (inyección de dependencias)** y
- la configuración y uso de objetos Java.

Muchas aplicaciones sólo necesitan de Spring Core sin necesidad de agregar módulos adicionales.

Otros módulos conocidos son:

- **AOP**: para trabajar con aspectos,
- **DAO**: para trabajar con base de datos,
- **MVC**: para la capa web,
- **Portlet MVC**: para trabajar con portlets,
- **JMS**: para mensajería y
- **Security**: para el manejo de seguridad.

Como se puede observar Spring nos da muchas opciones para poder agregar a nuestro proyecto. Estos no son los únicos módulos que nos ofrece Spring, sólo son los más importantes.

```mermaid
flowchart TD
    Boot["Spring Boot<br/>Arranque y autoconfiguración"] --> Core["Spring Framework<br/>Beans e inyección"]
    Core --> MVC["Spring MVC<br/>Entrada y salida web"]
    Core --> Datos["Acceso a datos"]
    Core --> Pruebas["Soporte de pruebas"]
```

## ¿Qué es Spring Boot?

**Spring Boot** permite ejecutar aplicaciones Spring de forma standalone, sin necesidad de un servidor de aplicaciones que despliegue ficheros war. Spring Boot permite compilar nuestras aplicaciones Web como un archivo .jar que podemos ejecutar como una aplicación Java normal (como alternativa a un archivo .war, que desplegaríamos en un servidor de aplicaciones). Una aplicación Spring Boot lleva incluido en el propio .jar un servidor web embebido (Tomcat) que se pone en marcha al lanzar la aplicación y sirve todas las páginas de la aplicación web. De esta forma, podemos distribuir nuestras aplicaciones de una forma mucho más sencilla, al poder configurar el servidor junto con la aplicación. Esto también es muy útil en arquitecturas de microservicios, puesto que permite distribuir nuestras aplicaciones como imágenes Docker que podemos escalar horizontalmente (algo muy complicado con un .war).

## ¿Qué añade Spring Boot?

| Pieza                         | Para qué nos sirve en el nuestro proyecto                                               |
| ----------------------------- | --------------------------------------------------------------------------------------- |
| Starters                      | Agrupan las dependencias de una función.                                                |
| Autoconfiguración             | Prepara componentes según las dependencias, las propiedades y los beans disponibles.    |
| Valores por defecto           | Dan un punto de partida. Podemos cambiar valores como el puerto mediante configuración. |
| Servidor embebido             | El proyecto web inicia Tomcat junto con la aplicación.                                  |
| Actuator y soporte de pruebas | Podemos añadir comprobaciones de estado y probar el comportamiento de la aplicación.    |

Es muy sencillo crear aplicaciones de Spring Boot desde cero usando la web Spring Initializr. En esta página puedes configurar los metadatos del proyecto y sus dependencias y descargar el proyecto como un ZIP con la estructura de directorios y el POM ya configurados. IntelliJ también presenta la opción de Spring initializr al crear un nuevo proyecto y seleccionar las dependencias que deseemos incluir.

Descomprime el ZIP, abre el proyecto en el IDE y comprueba que el JDK del proyecto coincide con el de la terminal. Ejecuta los comandos desde la raíz. En Windows, usa `mvnw.cmd` en lugar de `./mvnw`.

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

Trabajaremos con **Spring Boot 4.2.0 y JDK 25**. Spring Boot 4.2 requiere como mínimo Java 17, pero el proyecto de clase se configurará para compilar con Java 25. Utilizaremos **Maven Wrapper**, que ejecuta la versión de Maven indicada por el proyecto y la descarga en el primer uso si hace falta.
