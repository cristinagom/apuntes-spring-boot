La arquitectura separa la entrada, las reglas de negocio y el acceso a datos. El modelo representa los datos que circulan entre las capas.

```mermaid
flowchart LR
    C["Controlador"] --> S["Servicio"]
    S --> R["Repositorio"]
    R --> D[("Almacenamiento")]
    M["Modelo"] -. "tipos del dominio" .-> S
    M -. "tipos del dominio" .-> R
```

## Arquitectura de paquetes

El código Java se encuentra en `src/main/java` y las pruebas en `src/test/java`. Las plantillas se guardan en `src/main/resources/templates` y los archivos estáticos públicos en `src/main/resources/static`. Los recursos empaquetados se leen desde el classpath. Los archivos que la aplicación deba crear o modificar se guardan en una ruta externa al JAR.

```text
inventario/
├── .mvn/wrapper/
├── mvnw
├── mvnw.cmd
├── pom.xml
└── src/
    ├── main/
    │   ├── java/es/iesteis/app/
    │   │   ├── App.java
    │   │   ├── controller/
    │   │   ├── dto/
    │   │   ├── service/
    │   │   ├── repository/
    │   │   ├── model/
    │   │   ├── mapper/
    │   │   ├── exception/
    │   │   └── config/
    │   └── resources/
    │       ├── application.properties
    │       ├── templates/
    │       └── static/
    └── test/java/
```

En una aplicación pequeña, el código se puede agrupar por responsabilidades. Esta distribución es una convención organizativa y puede crecer a medida que aparecen nuevas necesidades.

| Paquete Java | Qué contiene |
| --- | --- |
| `controller` | Puntos de entrada y preparación de respuestas. |
| `service` | Casos de uso y reglas de negocio. |
| `repository` | Interfaces y clases que obtienen o guardan datos. |
| `model` | Conceptos y entidades del dominio. |
| `dto` | Tipos que describen los datos que entran o salen en una operación. |
| `mapper` | Conversiones entre el modelo y los tipos de entrada o de salida. |
| `exception` | Excepciones propias que conviene compartir en la aplicación. |
| `config` | Clases de configuración de Spring. |

El [capítulo de capas y modelo](003%20Capas%20y%20modelo.md) desarrolla las responsabilidades y muestra cómo se conectan en un ejemplo.

## La clase principal y el arranque

En el árbol anterior, la clase de entrada es `App` y está en el paquete raíz `es.iesteis.app`. La ejecución de Java comienza en su método `main`. La llamada a `SpringApplication.run(App.class, args)` inicia Spring Boot, crea el contexto y utiliza los argumentos de la aplicación. La clase generada por Spring Initializr puede tener otro nombre, por ejemplo `InventarioApplication`.

```java
package es.iesteis.app;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

@SpringBootApplication
public class App {
    public static void main(String[] args) {
        SpringApplication.run(App.class, args);
    }
}
```

| Qué reúne `@SpringBootApplication` | Para qué sirve                                                                             |
| ---------------------------------- | ------------------------------------------------------------------------------------------ |
| `@SpringBootConfiguration`         | Identifica la clase de configuración principal de Spring Boot.                             |
| `@EnableAutoConfiguration`         | Activa la configuración automática según las dependencias y la configuración del proyecto. |
| `@ComponentScan`                   | Busca componentes en el paquete de la clase principal y sus subpaquetes.                   |

Por ejemplo, si `App` está en `es.iesteis.app`, un servicio de `es.iesteis.app.service` entra en el escaneo por defecto. Un servicio de `es.iesteis.otraapp` queda fuera de ese recorrido.

## Dependencias

El fichero `pom.xml` declara las coordenadas del proyecto, el JDK que se usa para compilar, las dependencias y los plugins. El padre de Spring Boot gestiona las versiones de las dependencias incluidas en su catálogo. El plugin de Maven de Spring Boot prepara el JAR ejecutable cuando está configurado para el empaquetado. El Wrapper fija la distribución de Maven y descarga esa distribución si hace falta.

| Dependencia                                               | Uso                                                        |
| --------------------------------------------------------- | ---------------------------------------------------------- |
| `org.springframework.boot:spring-boot-starter` | Starter base de Spring Boot. Incluye soporte de autoconfiguración, registro y YAML. |
| `org.springframework.boot:spring-boot-starter-webmvc`     | Spring MVC, servidor embebido y respuestas HTTP            |
| `org.springframework.boot:spring-boot-starter-thymeleaf`  | Plantillas HTML                                            |
| `org.springframework.boot:spring-boot-starter-validation` | Restricciones de entrada con Jakarta Validation            |
| `org.springframework.boot:spring-boot-starter-data-jpa`   | JPA, Hibernate y repositorios                              |
| `com.h2database:h2`, ámbito `runtime`                     | Base SQL local en memoria                                  |
| `org.postgresql:postgresql`, ámbito `runtime`             | Controlador JDBC para PostgreSQL, cuando se use ese perfil |

En el proyecto web del catálogo, el starter base y los módulos del [núcleo de Spring Framework](001%20Qu%C3%A9%20es%20Spring.md#spring-core), como `spring-core`, `spring-beans` y `spring-context`, llegan como **dependencias transitivas** de `spring-boot-starter-webmvc`. El árbol de Maven muestra qué dependencia incorpora cada artefacto.

```shell
./mvnw dependency:tree
```

En Spring Boot 4, el starter `webmvc` es el recomendado para proyectos MVC nuevos. En proyectos anteriores es frecuente encontrar `spring-boot-starter-web`. Cuando se incorpora JPA, el POM incluye también el controlador JDBC de la base de datos del proyecto.

## Configuración y perfiles

Spring Boot carga la configuración general desde `src/main/resources`. La configuración puede definirse en `application.properties`, `application.yaml` o `application.yml`. Las extensiones `.yaml` y `.yml` representan el mismo formato y usan la misma sintaxis.

### La misma configuración en dos formatos

**En `application.properties`** cada ajuste ocupa una línea `clave=valor`. Los puntos indican los niveles de la clave.

```properties
spring.application.name=inventario
server.port=8080
```

**En `application.yaml` o `application.yml`** la sangría marca los niveles de la jerarquía. El ejemplo utiliza dos espacios por nivel.

```yaml
spring:
  application:
    name: inventario
server:
  port: 8080
```

La ruta YAML `spring → application → name` equivale a `spring.application.name`. Los dos ejemplos configuran la aplicación con el nombre `inventario` y el puerto `8080`. Se recomienda utilizar un solo formato de configuración en el proyecto. Si un archivo `.properties` y uno YAML definen la misma propiedad en la misma ubicación, prevalece `.properties`.

### Configuración por perfil

Los archivos con el nombre del perfil añaden o sobrescriben valores cuando ese perfil está activo. Para que el perfil `dev` cambie el puerto a `8081`, basta con uno de los siguientes archivos en `src/main/resources`.

**En `application-dev.properties`:**

```properties
server.port=8081
```

**En `application-dev.yaml` o `application-dev.yml`:**

```yaml
server:
  port: 8081
```

Con `dev` activo, el puerto cambia a `8081` y el nombre sigue siendo `inventario` porque el perfil solo cambia el puerto. El perfil `prod` sigue el mismo patrón con `application-prod.properties`, `application-prod.yaml` o `application-prod.yml`. Una variable de entorno como `SERVER_PORT` tiene prioridad sobre el archivo. El argumento de arranque `--server.port=8082` tiene prioridad sobre ambos. En producción, las credenciales se proporcionan mediante variables de entorno o el mecanismo de secretos del entorno de despliegue.

```shell
./mvnw spring-boot:run -Dspring-boot.run.profiles=dev
./mvnw spring-boot:run -Dspring-boot.run.arguments=--debug
```

El segundo comando genera un informe que indica qué condiciones de autoconfiguración se cumplieron. Ante un fallo de arranque, el registro permite localizar la causa.

| Síntoma | Qué comprobar |
| --- | --- |
| Puerto ocupado | Otra aplicación escucha en ese puerto |
| Bean de servicio ausente | Paquete bajo la clase principal, estereotipo e implementación disponibles |
| Fallo al configurar `DataSource` | Driver, URL JDBC y perfil activo |
| El JAR arranca con otro JDK que el IDE | Salida de `java -version` y `./mvnw -version` |
