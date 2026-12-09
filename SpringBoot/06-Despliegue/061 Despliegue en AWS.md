[Índice de Spring Boot](../index.md) · [Catálogo REST](../01-Web/012%20API%20REST%20y%20validaci%C3%B3n.md)

**Objetivo.** Empaquetar la aplicación de saludo y desplegarla en un entorno de prácticas autorizado y demostrar desde el navegador que funciona. Usa **Elastic Beanstalk Java SE en Amazon Linux 2023 con Corretto 25** si está habilitado en las cuentas del grupo. Como primer paso puedes desplegar solo la demo de [Nuestro primer proyecto](../00-Fundamentos/001%20Qu%C3%A9%20es%20Spring.md#nuestro-primer-proyecto-spring-boot), que no requiere una base remota. El catálogo queda como segundo paso.

## Preparar el JAR

Trabaja desde un proyecto que ya arranca localmente. Ejecuta las pruebas y empaqueta con el Wrapper.

```shell
./mvnw clean verify
java -jar target/spring-boot-greetings-0.0.1-SNAPSHOT.jar --server.port=5000
curl -i http://localhost:5000/greeting/Leia
```

Ejecuta el comando curl en otra terminal. En Elastic Beanstalk, nginx reenvía de forma predeterminada al puerto interno 5000. Configura `SERVER_PORT=5000` en las propiedades del entorno de la aplicación. Usa el dominio del entorno para probar el servicio desplegado.

## Crear el entorno de prácticas

1. En la región asignada, crea una aplicación de Elastic Beanstalk y un entorno de servidor web con la plataforma **Java SE**. Para esta práctica usa una instancia si el entorno del grupo lo permite.
2. Sube el único JAR ejecutable generado por Maven. La plataforma Java SE puede arrancar ese JAR directamente. Establece `SERVER_PORT=5000` y selecciona los roles de servicio e instancia indicados por el laboratorio.
3. Cuando el entorno esté disponible, abre `/greeting/Leia` y conserva el código de respuesta. Si configuras una ruta de comprobación de salud, usa una ruta GET que ya devuelva 200.
4. Cambia el texto del saludo, genera otro JAR y publica una nueva versión. Verifica el cambio en la misma URL.
5. Si aparece `502`, revisa primero que arranque Java y que el puerto de Spring coincida con el del proxy. Si aparece `404`, comprueba la ruta. Consulta los registros del entorno para distinguir ambos casos.

## Ampliación con SQL persistente

Para desplegar el catálogo de productos como segundo ejercicio, se empaqueta ese proyecto con el driver de PostgreSQL y se habilita el perfil `prod`. Usa una base de prácticas proporcionada o, si el laboratorio autoriza crearla, una instancia privada de Amazon RDS. Mantén el acceso al puerto JDBC limitado al grupo de seguridad de la aplicación. Usa datos de ejemplo y un mecanismo de acceso autorizado para una API con escrituras. Configura credenciales con los mecanismos del laboratorio y protege el acceso externo con HTTPS cuando se habilite para el grupo.

```properties
# application-prod.properties
spring.datasource.url=${DB_URL}
spring.datasource.username=${DB_USER}
spring.datasource.password=${DB_PASSWORD}
spring.jpa.hibernate.ddl-auto=validate
spring.jpa.open-in-view=false
```

Al arrancar el catálogo con el perfil `prod`, Spring Boot ejecuta Flyway sobre la base de PostgreSQL configurada. Flyway aplica las migraciones pendientes del proyecto y después Hibernate valida el esquema. [Migraciones de base de datos con Flyway](../02-SQL/024%20Migraciones%20con%20Flyway.md)

Establece `SPRING_PROFILES_ACTIVE=prod` y configura `CATALOG_EDITOR_PASSWORD` mediante el mecanismo de secretos del entorno. Verifica que el catálogo conserva un registro de prueba al volver a desplegar. La actividad se puede evaluar con el estado HTTP observado, la versión publicada, una línea pertinente del registro y la comprobación de los datos persistidos.

Termina el entorno al finalizar la práctica y revisa los recursos que creaste, incluida la base si era exclusiva del ejercicio. Elastic Beanstalk no tiene tarifa propia, pero los recursos asociados pueden facturarse mientras existan.

[Práctica complementaria: Docker con Spring Boot](062%20Docker%20con%20Spring%20Boot.md).
