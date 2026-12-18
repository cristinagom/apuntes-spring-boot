# 03 Spring Security

[Índice de Spring Boot](../index.md) · [Anterior: Flyway](../02-SQL/024%20Migraciones%20con%20Flyway.md) · [Siguiente: pruebas](../04-Pruebas/041%20Pruebas%20unitarias%20y%20MVC.md)

**Spring Security** es el módulo del ecosistema Spring que permite controlar el acceso a una aplicación. Se integra con Spring Boot y Spring MVC y proporciona mecanismos de autenticación, autorización y protección frente a ataques habituales en aplicaciones web.

| Concepto | Pregunta que responde | Ejemplo en la tienda |
| --- | --- | --- |
| **Autenticación** | ¿Quién realiza la petición? | Comprobar el nombre de usuario y la contraseña de un cliente. |
| **Autorización** | ¿Tiene permiso para realizar esa operación? | Permitir que un administrador cree productos y que un cliente consulte sus pedidos. |
| **Rol** | ¿Qué grupo de permisos tiene el usuario? | `USER` o `ADMIN`. |

Spring Security intercepta las peticiones HTTP mediante una **cadena de filtros** (`SecurityFilterChain`). Los filtros pueden identificar al usuario, comprobar sus permisos o aplicar medidas de seguridad. Si la petición supera las comprobaciones, llega al controlador de Spring MVC. La identidad y los permisos del usuario quedan disponibles en el `SecurityContext` mientras se procesa la petición.

```mermaid
flowchart LR
    C[Cliente] --> F["Filtros de Spring Security"]
    F --> A["Autenticación y autorización"]
    A -->|Acceso permitido| B[Controller]
    A -->|Acceso denegado| D["Login o error HTTP"]
    B --> S[Service]
    S --> R[Repository]
```

Vamos a estudiar tres configuraciones progresivas. En las dos primeras utilizaremos el inicio de sesión por formulario y en la tercera utilizaremos una API REST con tokens JWT. El código de referencia para la API es el repositorio [TiendaDawApi-SpringBoot](https://github.com/joseluisgs/TiendaDawApi-SpringBoot), que utiliza Spring Boot 3.5.6 y Gradle. Los ejemplos propios de estos apuntes utilizan Spring Boot 4.2 y Maven.

## 1. Seguridad básica

En una aplicación web Spring Boot convencional, **es suficiente con añadir la dependencia `spring-boot-starter-security` para que aparezca automáticamente una página de login al acceder a una ruta protegida desde el navegador**. Spring Boot configura la seguridad y Spring Security proporciona el formulario.

Si utilizamos Maven, añadimos esta dependencia en el `pom.xml`, dentro de `<dependencies>`.

```xml
<dependency>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-security</artifactId>
</dependency>
```

En TiendaDawApi-SpringBoot aparece la misma dependencia en el fichero `build.gradle.kts`.

```kotlin
implementation("org.springframework.boot:spring-boot-starter-security")
```

[Código de la tienda – dependencias](https://github.com/joseluisgs/TiendaDawApi-SpringBoot/blob/8ffcf5f2cb2d644a4683922ac4aef1ac85b1b886/tienda-api-spring-boot/build.gradle.kts)

### Probar la configuración por defecto

1. Añade la dependencia a una aplicación web sencilla que todavía utilice la autoconfiguración de seguridad, por ejemplo, la [aplicación de saludos](../00-Fundamentos/001%20Qu%C3%A9%20es%20Spring.md).
2. Recarga las dependencias de Maven y arranca la aplicación con `./mvnw spring-boot:run`.
3. Abre `http://localhost:8080/saludoplantilla/Ana` en el navegador. Spring te redirige a `/login`.
4. Introduce el usuario `user` y la contraseña aleatoria que se muestra en la consola al arrancar Spring Boot.

```text
Using generated security password: <contraseña-generada>
```

Una vez identificado, el navegador puede volver a la página solicitada. Para esta primera prueba basta con la dependencia y la configuración automática de Spring Boot. Si se desea fijar una cuenta de prácticas, pueden indicarse `spring.security.user.name` y `spring.security.user.password` en `application.properties`.

En las peticiones de una API, por ejemplo desde Postman, Spring Boot también puede aplicar HTTP Basic según el tipo de contenido que solicita el cliente. HTTP Basic utiliza la cabecera `Authorization: Basic ...` con las credenciales codificadas en Base64 y requiere HTTPS para protegerlas durante el transporte. El formulario del navegador y HTTP Basic son dos mecanismos de autenticación que ofrece la configuración inicial.

[AD completo – Seguridad básica](https://ad-completo.vercel.app/docs/unidades/04/contenidos/seguridad/seguridad-basica) · [Spring Boot – Seguridad web por defecto](https://docs.spring.io/spring-boot/reference/web/spring-security.html)

## 2. Seguridad personalizada

Cuando queremos definir qué páginas son públicas, quién puede acceder a cada operación o dónde se guardan las cuentas, creamos nuestra propia configuración de seguridad. Se suele colocar una clase `SecurityConfig.java` en el paquete `config` o `security`, dentro del paquete base de la aplicación.

### La clase SecurityConfig

| Anotación | Función |
| --- | --- |
| `@Configuration` | Identifica una clase que configura beans de Spring. |
| `@EnableWebSecurity` | Habilita la seguridad web. Spring Boot ya activa este soporte mediante la autoconfiguración. |
| `@Bean` | Registra el objeto que devuelve cada método en el contenedor para que Spring Security pueda utilizarlo. |
| `@EnableMethodSecurity` | Activa la autorización mediante anotaciones como `@PreAuthorize` en métodos de controladores o servicios. |

En una primera configuración personalizada necesitamos establecer las reglas HTTP, proporcionar las cuentas y configurar cómo se codifican las contraseñas. Lo podemos hacer mediante tres beans.

```java
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.HttpMethod;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.config.annotation.web.configuration.EnableWebSecurity;
import org.springframework.security.core.userdetails.User;
import org.springframework.security.core.userdetails.UserDetailsService;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.security.provisioning.InMemoryUserDetailsManager;
import org.springframework.security.web.SecurityFilterChain;

@Configuration
@EnableWebSecurity
public class SecurityConfig {

    @Bean
    SecurityFilterChain securityFilterChain(HttpSecurity http) throws Exception {
        return http
            .authorizeHttpRequests(auth -> auth
                .requestMatchers(HttpMethod.GET, "/v1/productos", "/v1/productos/**").permitAll()
                .requestMatchers("/v1/productos", "/v1/productos/**").hasRole("ADMIN")
                .anyRequest().authenticated())
            .formLogin(login -> login.permitAll())
            .build();
    }

    @Bean
    UserDetailsService userDetailsService(PasswordEncoder encoder) {
        var cliente = User.withUsername("cliente")
            .password(encoder.encode("cliente123"))
            .roles("USER")
            .build();

        var admin = User.withUsername("admin")
            .password(encoder.encode("admin123"))
            .roles("USER", "ADMIN")
            .build();

        return new InMemoryUserDetailsManager(cliente, admin);
    }

    @Bean
    PasswordEncoder passwordEncoder() {
        return new BCryptPasswordEncoder();
    }
}
```

Este ejemplo didáctico utiliza las rutas y los roles de la tienda con dos usuarios temporales en memoria. Puedes aplicarlo a una aplicación que exponga esos endpoints. La consulta de productos es pública y las operaciones de modificación requieren el rol `ADMIN`.

#### Método securityFilterChain(HttpSecurity http)

El parámetro `HttpSecurity` permite construir la cadena de filtros y definir cómo se protege cada petición. La llamada a `build()` devuelve el `SecurityFilterChain` que utiliza Spring Security.

| Método | Para qué sirve |
| --- | --- |
| `authorizeHttpRequests(...)` | Configura la autorización de las peticiones HTTP. |
| `requestMatchers("/ruta/**")` | Selecciona una ruta o conjunto de rutas. Admite también un método HTTP como `HttpMethod.GET`. |
| `permitAll()` | Permite acceder a la ruta aunque el usuario no haya iniciado sesión. |
| `authenticated()` | Exige que el usuario esté autenticado, con independencia de su rol. |
| `hasRole("ADMIN")` | Exige el rol indicado. Spring utiliza internamente la autoridad `ROLE_ADMIN`. |
| `hasAnyRole("USER", "ADMIN")` | Permite el acceso cuando el usuario tiene alguno de los roles indicados. |
| `anyRequest()` | Aplica una regla a las peticiones que no coincidieron con las anteriores. |
| `formLogin(...)` | Habilita el login mediante formulario. Se puede utilizar el formulario generado o indicar una página propia con `loginPage(...)`. |
| `httpBasic(Customizer.withDefaults())` | Habilita la autenticación HTTP Basic. |
| `logout(...)` | Permite personalizar el cierre de sesión. |
| `csrf(...)` | Configura la protección CSRF, que está activada por defecto. |

**El orden de las reglas importa.** Spring aplica la primera regla que coincide con la petición. Por eso se permite primero `GET /v1/productos` y se exige después `ADMIN` para el resto de peticiones a esas rutas. `anyRequest()` se sitúa al final.

[Spring Security – Autorización de peticiones HTTP](https://docs.spring.io/spring-security/reference/servlet/authorization/authorize-http-requests.html)

#### Método userDetailsService()

`UserDetailsService` permite recuperar la información que utiliza Spring Security para autenticar a un usuario. Su método `loadUserByUsername(String username)` devuelve un objeto `UserDetails` con el nombre de usuario, la contraseña codificada y las autoridades, entre otros datos.

En el ejemplo, `InMemoryUserDetailsManager` es una implementación de `UserDetailsService` que mantiene las cuentas en memoria. Cuando las cuentas se guardan en una base de datos, podemos crear un servicio que implemente esa interfaz y consulte un repositorio de Spring Data JPA, como veremos en la tienda.

#### Método passwordEncoder()

`PasswordEncoder` define cómo se transforma una contraseña antes de guardarla y cómo se comprueba durante el login. `BCryptPasswordEncoder` utiliza BCrypt, una función hash adaptativa para contraseñas. `encode()` produce el hash y `matches()` compara una contraseña introducida con un hash almacenado. Las contraseñas de demostración del ejemplo solo sirven para practicar en local.

[AD completo – Seguridad personalizada](https://ad-completo.vercel.app/docs/unidades/04/contenidos/seguridad/personalizacion) · [Spring Security – DaoAuthenticationProvider](https://docs.spring.io/spring-security/reference/servlet/authentication/passwords/dao-authentication-provider.html)

### La sesión de usuario y CSRF

Tras un login por formulario, Spring puede conservar la autenticación en la sesión HTTP. El navegador recibe una cookie como `JSESSIONID` y la envía automáticamente en las peticiones posteriores. Al cerrar sesión, Spring invalida el acceso asociado a dicha sesión.

Como la cookie se envía automáticamente, Spring Security protege las operaciones que modifican datos frente a **CSRF** (*Cross-Site Request Forgery*). Por ejemplo, un formulario `POST` debe aportar también un token CSRF válido. Thymeleaf puede incluirlo automáticamente en los formularios integrados con Spring. Conviene mantener esta protección en las aplicaciones con login por formulario y sesión. [Spring Security – Protección CSRF](https://docs.spring.io/spring-security/reference/servlet/exploits/csrf.html)

### Probar la seguridad personalizada en el catálogo

El [catálogo de los apuntes](../00-Fundamentos/003%20Aplicaci%C3%B3n%20de%20ejemplo.md) permite experimentar con esta configuración. Su clase `SecurityConfig` utiliza `formLogin(Customizer.withDefaults())`, usuarios en memoria y permisos diferentes para crear y consultar productos.

Desde la carpeta del proyecto `catalogo-productos`, arranca el módulo `catalog` y abre `http://localhost:8080/products`.

```shell
./mvnw -pl catalog spring-boot:run -Dspring-boot.run.profiles=dev
```

| Usuario de prácticas | Contraseña local | Permisos |
| --- | --- | --- |
| `reader` | `reader` | Puede ver y buscar productos. |
| `editor` | `editor` | Puede consultar y dar de alta productos. |

1. Entra como `reader` y abre `/products/new`. Recibirás `403 Forbidden` porque se exige `EDITOR`.
2. Pulsa **Sign out**, inicia sesión como `editor`, abre **New product** y guarda un producto.

El catálogo utiliza `csrf(csrf -> csrf.spa())`. Swagger UI envía el token en la cabecera `X-XSRF-TOKEN` para que las peticiones de escritura puedan realizarse desde la API con la sesión iniciada. En el perfil `prod` las contraseñas se proporcionan mediante `CATALOG_EDITOR_PASSWORD` y, opcionalmente, `CATALOG_READER_PASSWORD`.

## 3. Spring Security + JWT

Una API REST puede utilizar **JWT** (*JSON Web Token*) para autenticar las peticiones. El cliente puede ser una aplicación móvil, Postman o un frontend JavaScript. Después de iniciar sesión, recibe un token que adjunta en las peticiones posteriores. Spring Security se encarga de establecer la identidad de la petición y de aplicar las reglas de autorización.

### Qué es un JWT

Un JWT es un formato estandarizado para transportar datos (denominados *claims*). El JWT firmado habitual tiene tres partes codificadas y separadas por puntos.

```text
header.payload.signature
```

| Parte | Contenido |
| --- | --- |
| `header` | Tipo de token y algoritmo de firma, por ejemplo, `HS512`. |
| `payload` | Datos del token, como el identificador de usuario (`sub`), fecha de emisión (`iat`) y caducidad (`exp`). También puede contener roles. |
| `signature` | Firma que permite comprobar la autenticidad e integridad del contenido con una clave de confianza. |

La firma de un JWT no cifra su contenido. Cualquier persona que tenga un JWT firmado puede leer las dos primeras partes. Las contraseñas y los secretos deben mantenerse fuera del token. El servidor debe verificar la firma y la caducidad antes de utilizar esos datos para autenticar al usuario. También debe validar el emisor y la audiencia cuando forman parte del contrato de sus tokens.

[RFC 7519 – JWT](https://www.rfc-editor.org/rfc/rfc7519.html) · [RFC 8725 – Buenas prácticas para JWT](https://www.rfc-editor.org/rfc/rfc8725.html)

### Las clases de seguridad de TiendaDawApi-SpringBoot

La tienda implementa los JWT mediante Spring Security y la biblioteca `com.auth0:java-jwt:4.4.0`. Estas son las clases que intervienen en el proceso.

| Clase del proyecto | Responsabilidad |
| --- | --- |
| [`SecurityConfig`](https://github.com/joseluisgs/TiendaDawApi-SpringBoot/blob/8ffcf5f2cb2d644a4683922ac4aef1ac85b1b886/tienda-api-spring-boot/src/main/java/dev/joseluisgs/tiendaapidaw/config/auth/SecurityConfig.java) | Configura los filtros, las rutas, el codificador y la autenticación. |
| [`AuthenticationRestController`](https://github.com/joseluisgs/TiendaDawApi-SpringBoot/blob/8ffcf5f2cb2d644a4683922ac4aef1ac85b1b886/tienda-api-spring-boot/src/main/java/dev/joseluisgs/tiendaapidaw/rest/auth/controllers/AuthenticationRestController.java) | Expone `/signup` y `/signin`, recibe los DTO y responde con el token. |
| [`AuthenticationServiceImpl`](https://github.com/joseluisgs/TiendaDawApi-SpringBoot/blob/8ffcf5f2cb2d644a4683922ac4aef1ac85b1b886/tienda-api-spring-boot/src/main/java/dev/joseluisgs/tiendaapidaw/rest/auth/services/authentication/AuthenticationServiceImpl.java) | Registra usuarios y autentica las credenciales del login. |
| [`AuthUsersServiceImpl`](https://github.com/joseluisgs/TiendaDawApi-SpringBoot/blob/8ffcf5f2cb2d644a4683922ac4aef1ac85b1b886/tienda-api-spring-boot/src/main/java/dev/joseluisgs/tiendaapidaw/rest/auth/services/users/AuthUsersServiceImpl.java) | Implementa `loadUserByUsername()` y recupera las cuentas de la base de datos. |
| [`AuthUsersRepository`](https://github.com/joseluisgs/TiendaDawApi-SpringBoot/blob/8ffcf5f2cb2d644a4683922ac4aef1ac85b1b886/tienda-api-spring-boot/src/main/java/dev/joseluisgs/tiendaapidaw/rest/auth/repositories/AuthUsersRepository.java) | Busca o persiste los usuarios mediante JPA. |
| [`User`](https://github.com/joseluisgs/TiendaDawApi-SpringBoot/blob/8ffcf5f2cb2d644a4683922ac4aef1ac85b1b886/tienda-api-spring-boot/src/main/java/dev/joseluisgs/tiendaapidaw/rest/users/models/User.java) | Entidad que implementa `UserDetails`. Proporciona el usuario, el hash de la contraseña y las autoridades `ROLE_USER` y `ROLE_ADMIN` según sus roles. |
| [`JwtServiceImpl`](https://github.com/joseluisgs/TiendaDawApi-SpringBoot/blob/8ffcf5f2cb2d644a4683922ac4aef1ac85b1b886/tienda-api-spring-boot/src/main/java/dev/joseluisgs/tiendaapidaw/rest/auth/services/jwt/JwtServiceImpl.java) | Emite tokens firmados y realiza las comprobaciones del token. |
| [`JwtAuthenticationFilter`](https://github.com/joseluisgs/TiendaDawApi-SpringBoot/blob/8ffcf5f2cb2d644a4683922ac4aef1ac85b1b886/tienda-api-spring-boot/src/main/java/dev/joseluisgs/tiendaapidaw/config/auth/JwtAuthenticationFilter.java) | Intercepta las peticiones con un token Bearer y establece su autenticación en el contexto de seguridad. |

### SecurityConfig en una API con JWT

La clase de configuración de la tienda incluye `@Configuration`, `@EnableWebSecurity` y `@EnableMethodSecurity`. Recibe mediante el constructor un `UserDetailsService` y el filtro `JwtAuthenticationFilter`.

A continuación se muestra un fragmento del método `securityFilterChain()` de la tienda, reducido a las líneas relevantes para entender la autenticación. El repositorio incluye reglas adicionales para recursos estáticos, Swagger, WebSockets y otras rutas.

```java
@Bean
public SecurityFilterChain securityFilterChain(HttpSecurity http) throws Exception {
    http
        .csrf(AbstractHttpConfigurer::disable)
        .sessionManagement(manager -> manager.sessionCreationPolicy(STATELESS))
        .authorizeHttpRequests(request -> request
            .requestMatchers("/error/**").permitAll()
            .requestMatchers("/" + apiVersion + "/**").permitAll()
            .anyRequest().authenticated())
        .authenticationProvider(authenticationProvider())
        .addFilterBefore(jwtAuthenticationFilter,
            UsernamePasswordAuthenticationFilter.class);

    return http.build();
}
```

| Configuración | Función en la API |
| --- | --- |
| `csrf(AbstractHttpConfigurer::disable)` | Desactiva CSRF. Es adecuado para una API que autentica exclusivamente mediante tokens que el cliente añade explícitamente a la cabecera `Authorization`, sin cookies de autenticación ni HTTP Basic. |
| `sessionCreationPolicy(STATELESS)` | Spring Security no crea ni utiliza una sesión HTTP para conservar el contexto de autenticación. Cada petición protegida presenta el token. |
| `requestMatchers("/" + apiVersion + "/**").permitAll()` | Deja pasar desde el filtro de autorización HTTP las rutas de la API. La tienda comprueba permisos sobre operaciones concretas mediante `@PreAuthorize`. |
| `authenticationProvider(...)` | Registra el proveedor que comprueba las credenciales del inicio de sesión. |
| `addFilterBefore(...)` | Coloca nuestro filtro JWT antes de `UsernamePasswordAuthenticationFilter` dentro de la cadena. |

La tienda incluye también una web de productos que utiliza su propia sesión HTTP. Si se protege una web semejante con cookies, la configuración CSRF debe contemplar también esas rutas.

Además del `SecurityFilterChain`, la tienda declara estos tres beans en `SecurityConfig`.

| Método | Qué devuelve y para qué se utiliza |
| --- | --- |
| `passwordEncoder()` | Un `BCryptPasswordEncoder` para calcular y comprobar los hashes de las contraseñas. |
| `authenticationProvider()` | Un `DaoAuthenticationProvider` que utiliza el `UserDetailsService` para recuperar las cuentas y el `PasswordEncoder` para verificar las contraseñas. |
| `authenticationManager(AuthenticationConfiguration config)` | Devuelve `config.getAuthenticationManager()`. El servicio de autenticación lo utiliza al recibir un login para solicitar la validación de las credenciales. |

El bean del administrador de autenticación se obtiene a partir de la configuración de Spring Security.

```java
@Bean
public AuthenticationManager authenticationManager(AuthenticationConfiguration config)
        throws Exception {
    return config.getAuthenticationManager();
}
```

En Spring Security 7, el proveedor DAO puede registrarse mediante el siguiente método, equivalente a la configuración que utiliza la tienda en Spring Security 6. El servicio de usuarios y el codificador se reciben como dependencias.

```java
@Bean
AuthenticationProvider authenticationProvider(UserDetailsService userService,
                                                PasswordEncoder passwordEncoder) {
    var provider = new DaoAuthenticationProvider(userService);
    provider.setPasswordEncoder(passwordEncoder);
    return provider;
}
```

El `UserDetailsService` lo aporta en este caso `AuthUsersServiceImpl`, registrado con `@Service("userDetailsService")`. Spring puede inyectarlo en `SecurityConfig` porque implementa la interfaz `AuthUsersService`, que extiende `UserDetailsService`.

[Ver SecurityConfig completo de la tienda](https://github.com/joseluisgs/TiendaDawApi-SpringBoot/blob/8ffcf5f2cb2d644a4683922ac4aef1ac85b1b886/tienda-api-spring-boot/src/main/java/dev/joseluisgs/tiendaapidaw/config/auth/SecurityConfig.java) · [AD completo – Spring Security + JWT](https://ad-completo.vercel.app/docs/unidades/04/contenidos/seguridad/JWT)

### Registro y login. Cómo se obtiene el token

En el proyecto, `api.version` tiene por defecto el valor `v1`. `SecurityConfig` obtiene esa propiedad mediante `@Value("${api.version}")`. El controlador de autenticación recibe dos tipos de peticiones.

**Registro — `POST /v1/auth/signup`**

1. `AuthenticationRestController` recibe un `UserSignUpRequest` con los datos del nuevo usuario.
2. `AuthenticationServiceImpl` comprueba las contraseñas, codifica la contraseña con BCrypt y asigna el rol `USER`.
3. `AuthUsersRepository` guarda la entidad `User` y el servicio devuelve un JWT de la nueva cuenta.

**Inicio de sesión — `POST /v1/auth/signin`**

El cliente envía sus credenciales en el cuerpo JSON (usando un usuario previamente registrado).

```json
{
  "username": "cliente",
  "password": "cliente123"
}
```

`AuthenticationRestController` recibe el `UserSignInRequest` e invoca `signIn()` de `AuthenticationServiceImpl`. Este método entrega a Spring Security las credenciales recibidas.

```java
authenticationManager.authenticate(
    new UsernamePasswordAuthenticationToken(request.getUsername(), request.getPassword()));
```

El `AuthenticationManager` delega en el `DaoAuthenticationProvider`, que carga al usuario a través del servicio de usuarios y comprueba su contraseña con el `PasswordEncoder`. Si las credenciales son válidas, `AuthenticationServiceImpl` llama a `jwtService.generateToken(user)`. El controlador devuelve un objeto `JwtAuthResponse` en JSON.

```json
{
  "token": "<JWT generado por el servidor>"
}
```

```mermaid
sequenceDiagram
    participant C as Cliente
    participant A as AuthenticationRestController
    participant S as AuthenticationServiceImpl
    participant M as AuthenticationManager
    participant U as Servicio de usuarios
    participant J as JwtServiceImpl
    C->>A: POST /v1/auth/signin
    A->>S: signIn(request)
    S->>M: authenticate(credenciales)
    M->>U: Cargar usuario (mediante el proveedor)
    U-->>M: UserDetails
    M-->>S: Credenciales válidas
    S->>J: generateToken(user)
    J-->>S: JWT firmado
    S-->>A: JwtAuthResponse
    A-->>C: 200 OK con el token
```

El JWT emitido por la tienda contiene el nombre de usuario en `sub`, la fecha de emisión y la fecha de expiración. Sus roles se recuperan desde la base de datos al procesar las peticiones posteriores.

### Qué sucede al enviar el JWT a un endpoint protegido

Una vez obtenido el token, el cliente lo envía en la cabecera `Authorization` con el esquema `Bearer`. Por ejemplo, un usuario que quiera consultar sus pedidos hará una petición como esta.

```http
GET /v1/users/me/pedidos HTTP/1.1
Authorization: Bearer <JWT recibido en el login>
```

En el servidor interviene `JwtAuthenticationFilter`, que extiende `OncePerRequestFilter` y ejecuta su lógica en `doFilterInternal()`. Su flujo es el siguiente.

1. Lee la cabecera `Authorization`. Si falta o no empieza por `Bearer `, continúa la cadena y las reglas de autorización decidirán si se permite el acceso anónimo.
2. Extrae el JWT que acompaña al prefijo y procesa el token utilizando `JwtService`.
3. Recupera los detalles de la cuenta mediante `AuthUsersService`. Una implementación segura verifica la firma y vigencia del JWT, además de comprobar que la cuenta sigue habilitada.
4. Tras validar el token, construye un `UsernamePasswordAuthenticationToken` con el usuario y sus autoridades y lo coloca en el `SecurityContextHolder`.
5. Continúa la cadena de filtros. Spring Security verifica los permisos exigidos antes de ejecutar la operación.

**Comprobación importante en el código de referencia.** En la revisión consultada, `JwtServiceImpl` firma los tokens al emitirlos, pero al procesarlos emplea `JWT.decode()` y compara el nombre de usuario y la caducidad. La verificación criptográfica de la firma está pendiente en esa implementación. Con Auth0 debe utilizarse un verificador configurado con el algoritmo y la clave de confianza (`JWT.require(algoritmo).build().verify(token)`) antes de confiar en los datos del token. También debe rechazarse un token inválido y comprobarse que el usuario está habilitado antes de autenticar la petición. [Documentación de java-jwt](https://github.com/auth0/java-jwt#verify-a-jwt) · [Buenas prácticas JWT](https://www.rfc-editor.org/rfc/rfc8725.html)

### Cómo se aplican los roles en los controladores de la tienda

Gracias a `@EnableMethodSecurity`, la tienda puede proteger operaciones mediante `@PreAuthorize` (autorización antes de ejecutar un método). Esto es especialmente importante porque `SecurityConfig` permite las rutas bajo `/v1/**` a nivel HTTP.

Por ejemplo, `ProductosRestController` declara estas anotaciones para el método `createProduct()`.

```java
@PostMapping()
@PreAuthorize("hasRole('ADMIN')")
```

Si el usuario autenticado tiene `ROLE_ADMIN`, Spring permite ejecutar la creación del producto. Un usuario con exclusivamente `ROLE_USER` no tiene acceso a esa operación.

| Petición | Autorización en el proyecto |
| --- | --- |
| `POST /v1/auth/signup` | Pública. Permite registrar un usuario. |
| `POST /v1/auth/signin` | Pública. Permite iniciar sesión para obtener el token. |
| `GET /v1/productos` | Pública. Permite consultar productos. |
| `POST /v1/productos` | `ADMIN`. Permite crear productos. |
| `DELETE /v1/productos/{id}` | `ADMIN`. Permite eliminar productos. |
| `GET /v1/users/me/pedidos` | `USER`. Permite consultar los pedidos de la propia cuenta. |

El método `getPedidosByUsuario()` de `UsersRestController` recibe el usuario autenticado mediante `@AuthenticationPrincipal User user` y consulta sus pedidos usando `user.getId()`. Así puede identificar al propietario de los pedidos a partir de la autenticación.

[Código de ProductosRestController](https://github.com/joseluisgs/TiendaDawApi-SpringBoot/blob/8ffcf5f2cb2d644a4683922ac4aef1ac85b1b886/tienda-api-spring-boot/src/main/java/dev/joseluisgs/tiendaapidaw/rest/productos/controllers/ProductosRestController.java) · [Código de UsersRestController](https://github.com/joseluisgs/TiendaDawApi-SpringBoot/blob/8ffcf5f2cb2d644a4683922ac4aef1ac85b1b886/tienda-api-spring-boot/src/main/java/dev/joseluisgs/tiendaapidaw/rest/users/controllers/UsersRestController.java) · [Spring Security – Seguridad a nivel de método](https://docs.spring.io/spring-security/reference/servlet/authorization/method-security.html)

### Probar la API desde Postman

Con la API en ejecución y utilizando su URL base configurada, realiza un `POST /v1/auth/signin` con las credenciales de una cuenta existente. Copia el campo `token` de la respuesta. En una nueva petición, abre la pestaña **Authorization**, selecciona **Bearer Token** y pega el token.

- Consulta `GET /v1/productos` sin iniciar sesión. La lectura es pública.
- Con el token de un cliente `USER`, consulta `GET /v1/users/me/pedidos`.
- Con ese mismo token, intenta `DELETE /v1/productos/{id}`. El permiso de administrador es obligatorio.

En una API REST es conveniente distinguir `401 Unauthorized` (falta una autenticación válida) de `403 Forbidden` (se ha denegado el acceso). Los códigos concretos de respuesta dependen de los manejadores y filtros que configure la aplicación. Antes de utilizar la tienda como aplicación real hay que completar la verificación criptográfica indicada arriba.

## Comparación de las tres configuraciones

| | Seguridad básica | Seguridad personalizada con formulario | Spring Security + JWT |
| --- | --- | --- | --- |
| Inicio de sesión | Formulario generado por Spring (o HTTP Basic). | Formulario configurado por nosotros. | Endpoint REST que recibe credenciales y devuelve un JWT. |
| Usuarios | Usuario autoconfigurado `user`. | `UserDetailsService`, en memoria o base de datos. | Base de datos en la tienda, mediante `AuthUsersServiceImpl`. |
| Identidad entre peticiones | Sesión del navegador en el login por formulario. | Normalmente sesión y cookie. | Cabecera `Authorization: Bearer ...` en cada petición. |
| Autorización | Las rutas requieren autenticación por defecto. | Reglas configurables en `SecurityFilterChain`. | Reglas HTTP y `@PreAuthorize` en la tienda. |

**Actividad.** Explica qué parte de Spring Security interviene cuando un cliente introduce su contraseña por primera vez, qué componente examina el token en las peticiones posteriores y qué mecanismo comprueba si el cliente tiene permisos de administrador.
