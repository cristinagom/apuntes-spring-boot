[Índice de Spring Boot](../index.md) · [Anterior: documentos y Spring Data MongoDB](041%20MongoDB%20con%20Spring%20Data.md)

MongoDB guarda documentos BSON agrupados en colecciones. Un documento puede contener valores simples, listas y objetos anidados. El identificador `_id` identifica de forma única un documento dentro de su colección.

```mermaid
flowchart LR
    A["Base inventario"] --> B["Colección de prácticas"]
    B --> C["Documento de un producto"]
    C --> D["campos: nombre y existencias"]
    C --> E["lista: etiquetas"]
    C --> F["objeto: proveedor"]
```

## Crear y consultar desde `mongosh`

Los ejemplos emplean una colección de prácticas independiente de la aplicación. Se asigna un identificador fijo mediante `upsert` para poder repetir la carga.

```javascript
use inventario

db.productos_practica.updateOne(
  { _id: "cuaderno-a5" },
  { $set: {
      nombre: "Cuaderno A5",
      existencias: 30,
      etiquetas: ["papeleria", "oficina"],
      proveedor: { nombre: "Papel Norte", ciudad: "Vigo" }
  }},
  { upsert: true }
)
```

Un **filtro** selecciona documentos. Una **proyección** selecciona los campos que devuelve la consulta. La notación de puntos permite acceder a campos dentro de objetos.

```javascript
db.productos_practica.find(
  { etiquetas: "papeleria", "proveedor.ciudad": "Vigo", existencias: { $gte: 10 } },
  { _id: 0, nombre: 1, existencias: 1 }
).sort({ existencias: -1, nombre: 1 })
```

## Modificar y eliminar por identificador

```javascript
db.productos_practica.updateOne(
  { _id: "cuaderno-a5" },
  { $addToSet: { etiquetas: "reciclado" } }
)

db.productos_practica.deleteOne({ _id: "cuaderno-a5" })
```

`$addToSet` añade un valor al array si no estaba. El filtro por `_id` fija el documento que se modifica o elimina. Para seguir con los ejercicios de consulta después del borrado, se repite la carga inicial.

## Diseñar y observar un índice

```javascript
db.productos_practica.createIndex({ "proveedor.ciudad": 1, existencias: -1 })

db.productos_practica.find(
  { "proveedor.ciudad": "Vigo", existencias: { $gte: 10 } }
).sort({ existencias: -1 }).explain("executionStats")
```

Un índice compuesto puede ayudar a filtrar por ciudad y ordenar los productos por existencias. El plan de ejecución muestra si se recorrió un índice o la colección. En una colección pequeña se pueden obtener los mismos resultados por ambos caminos. Para comparar, interesa mirar el número de documentos examinados tras cargar más datos de prueba.

**Actividad.** Se insertan dos productos más y se muestran sus nombres y existencias para una ciudad. Después se decide si la ficha del producto debe guardar una copia de los datos del proveedor o una referencia a un proveedor compartido.
