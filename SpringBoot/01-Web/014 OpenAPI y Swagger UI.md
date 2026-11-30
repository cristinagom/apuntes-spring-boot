[Índice de Spring Boot](../index.md) · [API REST del catálogo](012%20API%20REST%20y%20validaci%C3%B3n.md) · [Flujo de una petición POST](../00-Fundamentos/008%20Flujo%20de%20una%20petici%C3%B3n%20POST.md)

**OpenAPI** describe el contrato de una API: rutas, métodos, parámetros, cuerpos y respuestas. **Swagger UI** presenta esa descripción y permite enviar peticiones a la API en funcionamiento desde el navegador. Es una comprobación manual que complementa las [pruebas automatizadas](../03-Pruebas/031%20Pruebas%20unitarias%20y%20MVC.md).

## Añadir la dependencia y arrancar la API

En Spring Boot **4.2.0**, el starter de springdoc **3.2.1** es compatible con Spring MVC. En el `pom.xml` se añade la dependencia siguiente dentro de `<dependencies>`.

```xml
<dependency>
    <groupId>org.springdoc</groupId>
    <artifactId>springdoc-openapi-starter-webmvc-ui</artifactId>
    <version>3.2.1</version>
</dependency>
```

El ejemplo utiliza el catálogo con [JPA y H2](../02-SQL/021%20Spring%20Data%20JPA%20y%20SQL.md). Se ejecuta `./mvnw spring-boot:run -Dspring-boot.run.profiles=dev` y se abren las siguientes rutas en el navegador. Si el perfil modifica el puerto, la dirección se ajusta al puerto que muestra el registro.

| Ruta local habitual | Qué muestra |
| --- | --- |
| `http://localhost:8080/v3/api-docs` | Descripción OpenAPI en JSON. |
| `http://localhost:8080/swagger-ui.html` | Documentación interactiva y operaciones que se pueden ejecutar. |

## Probar dos caminos del mismo POST

1. En Swagger UI se localiza `POST /api/productos`, se abre la operación y se pulsa **Try it out**. Se selecciona `application/json`.
2. Se introduce el cuerpo siguiente y se pulsa **Execute**.

```json
{
  "nombre": "Cuaderno A5",
  "marca": "Papel Norte"
}
```

3. Se comprueba el estado **201**, el identificador asignado y la cabecera **Location**. La ruta indicada se puede consultar con `GET /api/productos/{id}`.
4. Se vuelve a ejecutar el POST con `"nombre": ""`. Se comprueba el estado **400** y el detalle de validación. Se compara el resultado con la rama de error del [diagrama de la petición](../00-Fundamentos/008%20Flujo%20de%20una%20petici%C3%B3n%20POST.md).

El bloque **Server response** muestra la respuesta real. La documentación generada puede describir una operación sin enumerar todos sus errores de negocio. Si se quiere que el contrato muestre expresamente los estados esperados, se pueden documentar con anotaciones como `@ApiResponse` después de verificar el comportamiento real.
