[Índice de Spring Boot](../index.md) · [Introducción a REST](../01-Web/012%20API%20REST%20y%20validaci%C3%B3n.md) · [Ejemplo con GraphQL](061%20Spring%20Security%20y%20GraphQL.md)

Una misma aplicación puede ofrecer formas diferentes de comunicarse. La decisión depende de quién inicia el intercambio, qué espera recibir y si ambos lados necesitan enviar mensajes durante la interacción.

| Enfoque | Cómo se comunica | Ejemplo con el catálogo |
| --- | --- | --- |
| **REST** | El cliente solicita o modifica recursos mediante peticiones HTTP. | `GET /api/productos/12` consulta un producto. |
| **GraphQL** | El cliente elige los campos que necesita según un esquema. Suele enviar la operación por HTTP. | Una pantalla solicita nombre y marca, mientras que otra pide también disponibilidad. |
| **Webhook** | Un servicio envía una petición HTTP a la URL de otro servicio al producirse un evento. | El catálogo notifica a otro sistema que se añadió un producto. |
| **WebSocket** | El cliente y el servidor intercambian mensajes sobre una conexión abierta. | Dos personas colaboran en la misma pantalla de inventario. |
| **SSE** | El servidor envía eventos hacia un cliente mediante una respuesta HTTP abierta. | La pantalla recibe actualizaciones de disponibilidad durante su consulta. |

```mermaid
flowchart LR
    C["Cliente"] <-->|"Consulta y respuesta: REST o GraphQL"| S["Servidor"]
    C <-->|"Mensajes: WebSocket"| S
    S -->|"Eventos: SSE"| C
    S -->|"HTTP tras un evento: webhook"| R["Otro servicio"]
```

## Ejemplo. Un producto nuevo, cuatro necesidades

- Una aplicación que quiere **leer el producto ahora** puede hacer un GET al recurso REST.
- Una pantalla que solo necesita **dos campos** puede solicitarlos mediante GraphQL si la API lo ofrece.
- Otro sistema que quiere **enterarse cuando se crea** el producto puede registrar un webhook. Si hay reintentos, debe poder reconocer entregas duplicadas.
- Una pantalla colaborativa que necesita **enviar y recibir cambios** continuamente puede usar WebSocket.

HTTP es el protocolo sobre el que se suelen exponer REST, GraphQL y los webhooks. Un webhook describe una notificación entre aplicaciones. WebSocket define un canal bidireccional. Estos mecanismos pueden convivir en el mismo proyecto.

**Actividad.** Se elige un mecanismo para consultar los datos de un producto, avisar a un sistema externo y actualizar una pantalla en tiempo real. Se señala quién inicia cada comunicación.
