[Índice de Spring Boot](../index.md) · [Anterior: jerarquías con JPA](023%20Jerarqu%C3%ADas%20de%20entidades%20con%20JPA.md) · [Siguiente: Spring Security](../03-Seguridad/031%20Spring%20Security.md)

**Flyway** aplica cambios a la estructura o a los datos de una base. Cada cambio, como crear una tabla o añadir un índice, se escribe en un fichero SQL numerado que se guarda en Git junto con la aplicación. Flyway ejecuta las migraciones pendientes por orden de versión y registra las aplicadas y sus sumas de comprobación en `flyway_schema_history`. Con una base persistente, el siguiente arranque continúa desde el estado registrado. [Migraciones versionadas de Flyway](https://documentation.red-gate.com/flyway/flyway-concepts/migrations/versioned-migrations)

## Integración con Spring Boot

En Spring Boot 4, declara el starter en el `pom.xml` para que las migraciones se ejecuten al arrancar. Para PostgreSQL, el proyecto también incluye `org.flywaydb:flyway-database-postgresql` y su controlador JDBC. [Migraciones al arrancar con Spring Boot](https://docs.spring.io/spring-boot/how-to/data-initialization.html)

```xml
<dependency>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-flyway</artifactId>
</dependency>
```

Spring Boot usa la conexión configurada en `spring.datasource`. Busca los scripts en `src/main/resources/db/migration` por defecto. Un nombre como `V5__create_product_details.sql` lleva el prefijo `V`, la versión, dos guiones bajos y una descripción. En `application.yaml`, `spring.jpa.hibernate.ddl-auto` vale `validate`. Primero Flyway actualiza la base y después Hibernate comprueba que las tablas encajan con las entidades.

## Las migraciones del catálogo

| Versión | Carpeta | Qué hace |
| --- | --- | --- |
| `V1__crear_catalogo.sql` | `db/migration` | Crea el esquema original. |
| `V2__datos_de_clase.sql` | `db/demo` | Inserta tres productos de clase. |
| `V3__rename_schema_to_english.sql` | `db/migration` | Renombra tablas y columnas a inglés conservando sus filas y claves. |
| `V4__translate_sample_products.sql` | `db/demo` | Traduce los tres registros de ejemplo. |
| `V5__create_product_details.sql` | `db/migration` | Crea la tabla de fichas de producto de la relación uno a uno. |

El perfil `dev` añade `classpath:db/demo` en `application-dev.yaml`, así que las cinco migraciones se ejecutan en H2. Con `prod`, Flyway aplica en PostgreSQL las versiones de `db/migration`. Las versiones 2 y 4 pertenecen a los datos de clase.

La migración a inglés sirve como ejemplo de cómo evolucionar un esquema ya desplegado. Los ficheros históricos V1 y V2 conservan sus nombres y contenido. Los cambios se hacen en versiones nuevas para que Flyway pueda validar los scripts ya aplicados. Este fragmento de V3 muestra el cambio de la tabla de productos. [Historial de migraciones de Flyway](https://documentation.red-gate.com/flyway/flyway-concepts/migrations/flyway-schema-history-table)

```sql
alter table productos rename to products;
alter table products rename column nombre to name;
alter table products rename column marca to brand;
```

## Práctica. Añadir un índice

Guarda este SQL en `catalog/src/main/resources/db/migration/V6__index_products_by_brand.sql`.

```sql
create index idx_products_brand on products (brand);
```

Arranca desde la raíz con `./mvnw -pl catalog spring-boot:run -Dspring-boot.run.profiles=dev`. Busca en el registro la aplicación de la versión 6. H2 en memoria comienza con una base nueva en cada ejecución. En una base persistente que ya está en la versión 5, al arrancar con el nuevo fichero solo queda pendiente la versión 6.
