[Índice de Spring Boot](../index.md) · [Spring Security](../03-Seguridad/031%20Spring%20Security.md)

## Introducción a GraphQL

GraphQL describe qué puede consultar un cliente y le permite seleccionar campos. El servicio de catálogo puede seguir siendo el mismo que usa REST. Prueba esta parte en el catálogo con la sesión iniciada.

Añade `spring-boot-starter-graphql` al proyecto MVC y crea `src/main/resources/graphql/schema.graphqls`.

```graphql
type Product {
  id: ID!
  name: String!
  brand: String!
}

type Query {
  products(name: String): [Product!]!
}
```

En una clase `@Controller` independiente, recibe `CatalogService` por constructor y conecta el campo `Query.products` al servicio.

```java
@QueryMapping
public List<ProductOutput> products(@Argument String name) {
    return catalog.findProducts(name == null ? "" : name);
}
```

`@QueryMapping` y `@Argument` pertenecen a `org.springframework.graphql.data.method.annotation`. En `/graphiql`, abre **Headers** y añade `{"X-XSRF-TOKEN":"<cookie value>"}` usando el valor de `XSRF-TOKEN` que aparece en las cookies de localhost en las herramientas del navegador. La consulta viaja en un `POST /graphql` con contenido JSON.

```json
{"query":"{ products(name: \"notebook\") { name brand } }"}
```

La respuesta incluirá los campos solicitados dentro de `data.products`. Una operación que modifica datos se define en `Mutation` y se enlaza con `@MutationMapping`. Al resolverla, conserva la validación de entrada y aplica las reglas que ya existen en el servicio.

**Actividad.** Pide solo el nombre y repite con la marca y el ID. Explica dónde aplicarías la autorización si una futura mutación crease productos desde un endpoint compartido por consultas y mutaciones.
