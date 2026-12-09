[Índice de Spring Boot](../index.md) · [Anterior: excepciones](007%20Gesti%C3%B3n%20de%20excepciones.md) · [Práctica con Swagger UI](../01-Web/014%20OpenAPI%20y%20Swagger%20UI.md)

Una petición para **crear un producto** permite ver cómo se conectan los conceptos estudiados: DTO, controlador, servicio, repositorio y tratamiento de errores. El ejemplo enlaza con la [API del catálogo](../01-Web/012%20API%20REST%20y%20validaci%C3%B3n.md).

![Flujo de creación de un producto con POST. La validación decide si la petición llega al controlador o devuelve un error 400.](../recursos/Flujo%20de%20una%20petici%C3%B3n%20POST.svg)

1. **El cliente envía la petición.** La operación `POST /api/products` lleva un cuerpo JSON con el nombre y la marca. Swagger UI puede actuar como cliente desde un navegador con la sesión de editor iniciada.
2. **Spring prepara la entrada.** Convierte el JSON en un DTO y comprueba las restricciones declaradas. Si el nombre está vacío, la validación falla antes de ejecutar el método del controlador y la API devuelve `400 Bad Request`.
3. **El controlador delega.** Cuando los datos son válidos, llama al servicio con el DTO. El controlador conoce la petición y la respuesta.
4. **El servicio resuelve la operación.** Prepara el nuevo producto, encarga al repositorio que lo guarde y devuelve los datos que la API quiere mostrar.
5. **El controlador responde.** Con el resultado del servicio, prepara `201 Created`, envía una representación del producto e indica la ruta del recurso en la cabecera `Location`.

**Actividad.** Antes de probarlo en el navegador, se predice qué pasos se ejecutan al enviar un nombre vacío y cuáles se ejecutan al enviar un nombre válido. Después se verifica cada predicción en [Swagger UI](../01-Web/014%20OpenAPI%20y%20Swagger%20UI.md).
