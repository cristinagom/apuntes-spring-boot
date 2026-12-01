[Índice de Spring Boot](../index.md) · [Siguiente: anatomía y configuración](002%20Arquitectura%20de%20un%20proyecto%20Spring%20Boot.md)

## ¿Qué es Spring Framework?

**Spring** es un ecosistema de proyectos para desarrollar aplicaciones en Java. Su base es **Spring Framework**, un framework de código abierto que ofrece soporte para tareas habituales como atender peticiones web, acceder a bases de datos y realizar pruebas. Así podemos dedicar más tiempo al código que resuelve el problema de nuestra aplicación. [Spring Framework](https://spring.io/projects/spring-framework/)

**Características principales**

- Spring se encarga de la **gestión de componentes** como controladores y servicios. A esos objetos se les llama **beans**. [Beans](004%20Beans.md)
- Con la **inyección de dependencias**, una clase declara qué objetos necesita y Spring se los proporciona. Por ejemplo, en la aplicación de saludos el controlador recibe de Spring el servicio que prepara `Hola Leia`. [Inyección de dependencias](005%20Inyecci%C3%B3n%20de%20dependencias.md)
- Su **diseño modular** permite usar las piezas que necesite el proyecto. Por ejemplo, Spring MVC atiende peticiones HTTP, el soporte de acceso a datos ayuda a trabajar con bases de datos y las herramientas de pruebas permiten comprobar el funcionamiento de la aplicación.

## ¿Qué es Spring Boot?

**Spring Boot** es un proyecto que se apoya en Spring Framework y simplifica la creación, configuración y ejecución de sus aplicaciones. [Spring Boot](https://spring.io/projects/spring-boot/)

**Características principales**

- Los **starters** agrupan las dependencias necesarias para una tarea, como crear una aplicación web.
- La **autoconfiguración** prepara parte de la aplicación a partir de las dependencias disponibles. Spring Boot ofrece valores por defecto que se pueden cambiar, como el puerto del servidor.
- Las aplicaciones web pueden usar un **servidor embebido**. En el proyecto de saludos, Tomcat se inicia al arrancar la aplicación.
- El **JAR ejecutable** permite empaquetar la aplicación con sus dependencias y arrancarla con `java -jar`.

Para generar un proyecto desde cero, podemos elegir las dependencias y descargar un ZIP con el proyecto inicial. [Spring Initializr](https://start.spring.io/)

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
