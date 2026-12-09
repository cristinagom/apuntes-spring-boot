[Índice de Spring Boot](../index.md) · [Anterior: Flyway](../02-SQL/024%20Migraciones%20con%20Flyway.md) · [Siguiente: pruebas](../04-Pruebas/041%20Pruebas%20unitarias%20y%20MVC.md)

**Spring Security** comprueba quién hace una petición y qué puede hacer. La **autenticación** identifica al usuario cuando inicia sesión. La **autorización** decide si ese usuario tiene permiso para usar una ruta o ejecutar una operación.

## Probar el login del catálogo

Al añadir `spring-boot-starter-security` a una aplicación web, Spring Boot activa una configuración de seguridad. Cuando se deja la configuración inicial, Spring Boot proporciona un usuario de desarrollo y Spring Security genera la página de login. El catálogo conserva esa página y define sus propias cuentas y reglas. [Seguridad web con Spring Boot](https://docs.spring.io/spring-boot/reference/web/spring-security.html) · [Inicio de sesión por formulario](https://docs.spring.io/spring-security/reference/servlet/authentication/passwords/form.html)

Arranca el módulo `catalog` y abre `http://localhost:8080/products`. El navegador irá a `/login`. Después de iniciar sesión volverá al listado.

```shell
./mvnw -pl catalog spring-boot:run -Dspring-boot.run.profiles=dev
```

| Usuario de prácticas | Contraseña local | Permisos |
| --- | --- | --- |
| `reader` | `reader-demo` | Puede ver y buscar productos. |
| `editor` | `catalog-demo` | Puede consultar y dar de alta productos. |

1. Entra como `reader` y comprueba que puedes ver `/products`. Si abres `/products/new`, recibirás `403 Forbidden`.
2. Pulsa **Sign out** en el listado e inicia sesión como `editor`. Abre **New product**, guarda un producto y comprueba que aparece en el listado.

El perfil `prod` requiere definir `CATALOG_EDITOR_PASSWORD`. Para disponer también de una cuenta `reader` en ese perfil, define `CATALOG_READER_PASSWORD`. Las cuentas se cargan en memoria mediante `InMemoryUserDetailsManager`. `PasswordEncoderFactories.createDelegatingPasswordEncoder()` permite registrar las contraseñas codificadas.

## Las reglas del catálogo

Este es el método de configuración de `SecurityConfig`. Las reglas se evalúan en orden y la primera que coincide decide el acceso. `hasRole("EDITOR")` permite al editor acceder al formulario de alta y crear productos desde la web o la API.

```java
@Bean
SecurityFilterChain securityFilterChain(HttpSecurity http) throws Exception {
    return http
        .authorizeHttpRequests(auth -> auth
            .requestMatchers("/css/**", "/actuator/health", "/error").permitAll()
            .requestMatchers(HttpMethod.GET, "/products/new").hasRole("EDITOR")
            .requestMatchers(HttpMethod.POST, "/api/products", "/products").hasRole("EDITOR")
            .anyRequest().authenticated())
        .formLogin(Customizer.withDefaults())
        .csrf(csrf -> csrf.spa())
        .build();
}
```

Tras el login, Spring guarda la autenticación en la sesión. El navegador envía la cookie de sesión en las peticiones siguientes. Los formularios Thymeleaf envían un token **CSRF**, que permite comprobar que la petición de escritura se originó en la aplicación. En Swagger UI, la configuración del catálogo envía el token en la cabecera `X-XSRF-TOKEN` para que también puedas practicar el alta desde la API con la sesión iniciada. [Protección CSRF en Spring Security](https://docs.spring.io/spring-security/reference/servlet/exploits/csrf.html)

## Una primera idea de JWT

Un **JWT** es un formato de token. En una API que utilice JWT firmados, un emisor de confianza entrega un token al cliente. El cliente lo presenta en cada petición mediante `Authorization: Bearer <token>`. El servidor comprueba la firma, quién lo emitió, a qué API va dirigido y si ha caducado. Después aplica las reglas de acceso usando los datos validados del token. [Estándar JWT](https://www.rfc-editor.org/rfc/rfc7519.html) · [Buenas prácticas de validación de JWT](https://www.rfc-editor.org/rfc/rfc8725.html)

La firma permite comprobar que el contenido es auténtico. El contenido de un JWT firmado puede leerse, así que las contraseñas y otros secretos se mantienen fuera del token. Spring Security ofrece `JwtDecoder` para verificar y leer JWT. En la práctica del catálogo usaremos el formulario y la sesión que acabas de probar. [API de JwtDecoder](https://docs.spring.io/spring-security/reference/api/java/org/springframework/security/oauth2/jwt/JwtDecoder.html)
