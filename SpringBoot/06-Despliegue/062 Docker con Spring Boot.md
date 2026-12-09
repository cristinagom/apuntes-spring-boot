[Índice de Spring Boot](../index.md) · [Despliegue en AWS](061%20Despliegue%20en%20AWS.md)

Una **imagen** reúne la aplicación y el entorno necesario para arrancarla. Un **contenedor** es una instancia de esa imagen en ejecución. Un **Dockerfile** describe cómo se construye la imagen. **Docker Compose** permite declarar la aplicación, sus parámetros y los servicios que necesita en un fichero.

```mermaid
flowchart LR
    A["Código Java"] -->|"Maven package"| J["JAR ejecutable"]
    J -->|"docker build + Dockerfile"| I["Imagen greetings"]
    I -->|"docker run"| C["Contenedor en puerto 8080"]
    N["Navegador: localhost:8081"] --> C
```

## Empaquetar la aplicación de saludo

La práctica comienza con la demo de [Nuestro primer proyecto](../00-Fundamentos/001%20Qu%C3%A9%20es%20Spring.md#nuestro-primer-proyecto-spring-boot) ejecutándose en local. Para reutilizar el ejemplo con el [catálogo SQL](../02-SQL/021%20Spring%20Data%20JPA%20y%20SQL.md), se ajusta el nombre del JAR y se activa su perfil `dev` con H2.

```shell
./mvnw clean package
```

En el mismo directorio que `pom.xml` se crea el siguiente `Dockerfile`. `COPY` señala el nombre del JAR generado. Si el proyecto usa otro nombre o versión, se adapta esa ruta.

```dockerfile
FROM amazoncorretto:25
WORKDIR /app
COPY target/spring-boot-greetings-0.0.1-SNAPSHOT.jar app.jar
USER 10001:10001
EXPOSE 8080
ENTRYPOINT ["java", "-jar", "/app/app.jar"]
```

La imagen base aporta Java 25. El contenedor ejecuta el JAR con un usuario sin privilegios de administrador. `EXPOSE` documenta el puerto interno. La publicación del puerto se configura al arrancar el contenedor.

El fichero `.dockerignore` siguiente limita el contexto de construcción a lo que se usa en esta práctica.

```dockerignore
**
!Dockerfile
!target/
!target/spring-boot-greetings-0.0.1-SNAPSHOT.jar
```

## Construir, arrancar y comprobar

```shell
docker build -t greetings:1.0 .
docker run -d --name greetings -p 127.0.0.1:8081:8080 greetings:1.0

docker logs -f greetings
```

Desde otra terminal se prueba `curl -i http://localhost:8081/greeting/Leia`. El puerto `8081` pertenece al equipo anfitrión y `8080` al contenedor. `127.0.0.1` deja el puerto de esta práctica accesible localmente. `Ctrl+C` sale del seguimiento de registros y el contenedor sigue activo hasta que se detiene.

```shell
docker stop greetings
docker rm greetings
```

Si el equipo usa Docker Compose, el mismo entorno se puede declarar en `compose.yaml`. Conviene detener el contenedor anterior antes de ejecutar Compose para liberar el puerto.

```yaml
services:
  greetings:
    build: .
    image: greetings:1.0
    ports:
      - "127.0.0.1:8081:8080"
```

```shell
docker compose up --build -d
docker compose logs -f greetings
docker compose down
```

## Qué cambia al incorporar una base persistente

Con H2 en memoria, los datos desaparecen cuando se detiene el proceso. Para guardar datos entre arranques, se puede utilizar un servicio de base de datos independiente con un **volumen**. En Compose, dos servicios de la misma red se identifican por nombre. Si PostgreSQL se define como servicio `db`, la URL JDBC del contenedor Spring podría ser `jdbc:postgresql://db:5432/inventory`. Dentro del contenedor de Spring, `localhost` apunta al propio contenedor Spring. Las credenciales se proporcionan al arrancar y las migraciones preparan el esquema.

**Actividad.** Se ejecuta la misma imagen dos veces, publicando primero `8081` y luego `8082`. ¿Qué puerto sigue usando Spring dentro del contenedor? ¿Qué cambia si se modifica el código y se recompila el JAR sin reconstruir la imagen?
