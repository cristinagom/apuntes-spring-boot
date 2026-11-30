[Índice de Spring Boot](../index.md)

## Introducción a Spring Security

**Autenticar** es comprobar quién hace la petición. **Autorizar** es decidir si puede realizar la operación. En una API, `401` suele señalar que falta autenticación válida y `403` que una petición autenticada carece del permiso exigido.

Para explorar estas reglas, añade `spring-boot-starter-security` y declara un bean `SecurityFilterChain` en una clase `@Configuration`. El siguiente método permite la lectura del catálogo y pide el rol `EDITOR` para crear un producto. El inicio de sesión por formulario permite practicar localmente con una sesión y un usuario del laboratorio.

```java
@Bean
SecurityFilterChain seguridad(HttpSecurity http) throws Exception {
    return http
        .authorizeHttpRequests(auth -> auth
            .requestMatchers(HttpMethod.GET, "/api/productos", "/api/productos/**").permitAll()
            .requestMatchers(HttpMethod.POST, "/api/productos").hasRole("EDITOR")
            .anyRequest().denyAll())
        .formLogin(Customizer.withDefaults())
        .build();
}
```

Importa `HttpMethod` de `org.springframework.http`, `Customizer` de `org.springframework.security.config`, `HttpSecurity` de `org.springframework.security.config.annotation.web.builders` y `SecurityFilterChain` de `org.springframework.security.web`. Añade una fuente de usuarios con dos cuentas de prácticas y contraseñas codificadas. Los formularios que escriben con sesión deben enviar el token CSRF. Una API con autenticación mediante token puede diseñarse como servidor de recursos OAuth 2.0 con `spring-boot-starter-security-oauth2-resource-server`. En ese caso el servidor valida el JWT emitido por el proveedor de identidad, incluida la firma, el emisor y los límites de validez aplicables.

**Actividad.** Comprueba los permisos con una sesión sin rol y otra con rol de editor. Usa un test de seguridad o envía un token CSRF válido al probar un POST con sesión. Distingue el rechazo por rol del rechazo por protección CSRF.

## Introducción a GraphQL

GraphQL describe qué puede consultar un cliente y le permite seleccionar campos. El servicio de catálogo puede seguir siendo el mismo que usa REST. Prueba esta parte en el proyecto REST sin activar aún el ejemplo de seguridad anterior, o configura expresamente los permisos para el endpoint GraphQL.

Añade `spring-boot-starter-graphql` al proyecto MVC y crea `src/main/resources/graphql/catalogo.graphqls`.

```graphql
type Producto {
  id: ID!
  nombre: String!
  marca: String!
}

type Query {
  productos(nombre: String): [Producto!]!
}
```

En una clase `@Controller` independiente, recibe `CatalogoService` por constructor y conecta el campo `Query.productos` al servicio.

```java
@QueryMapping
public List<ProductoSalida> productos(@Argument String nombre) {
    return catalogo.listar(nombre == null ? "" : nombre);
}
```

`@QueryMapping` y `@Argument` pertenecen a `org.springframework.graphql.data.method.annotation`. Envía una petición de ejemplo con `POST /graphql`, contenido JSON y la consulta en la propiedad `query`.

```json
{"query":"{ productos(nombre: \"cuaderno\") { nombre marca } }"}
```

La respuesta incluirá los campos solicitados dentro de `data.productos`. Una operación que modifica datos se define en `Mutation` y se enlaza con `@MutationMapping`. Al resolverla, conserva la validación de entrada y aplica las reglas que ya existen en el servicio.

**Actividad.** Pide solo el nombre y repite con la marca y el ID. Explica dónde aplicarías la autorización si una futura mutación crease productos desde un endpoint compartido por consultas y mutaciones.
