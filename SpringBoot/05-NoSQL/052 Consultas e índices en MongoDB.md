[Índice de Spring Boot](../index.md) · [Anterior: documentos y Spring Data MongoDB](051%20MongoDB%20con%20Spring%20Data.md)

MongoDB guarda documentos BSON agrupados en colecciones. Un documento puede contener valores simples, listas y objetos anidados. El identificador `_id` identifica de forma única un documento dentro de su colección.

```mermaid
flowchart LR
    A["Base inventory"] --> B["Colección de prácticas"]
    B --> C["Documento de un product"]
    C --> D["campos: name y stock"]
    C --> E["lista: tags"]
    C --> F["objeto: supplier"]
```

## Crear y consultar desde `mongosh`

Los ejemplos emplean una colección de prácticas independiente de la aplicación. Se asigna un identificador fijo mediante `upsert` para poder repetir la carga.

```javascript
use inventory

db.products_practice.updateOne(
  { _id: "a5-notebook" },
  { $set: {
      name: "A5 Notebook",
      stock: 30,
      tags: ["stationery", "office"],
      supplier: { name: "North Paper", city: "Vigo" }
  }},
  { upsert: true }
)
```

Un **filtro** selecciona documentos. Una **proyección** selecciona los campos que devuelve la consulta. La notación de puntos permite acceder a campos dentro de objetos.

```javascript
db.products_practice.find(
  { tags: "stationery", "supplier.city": "Vigo", stock: { $gte: 10 } },
  { _id: 0, name: 1, stock: 1 }
).sort({ stock: -1, name: 1 })
```

## Modificar y eliminar por identificador

```javascript
db.products_practice.updateOne(
  { _id: "a5-notebook" },
  { $addToSet: { tags: "recycled" } }
)

db.products_practice.deleteOne({ _id: "a5-notebook" })
```

`$addToSet` añade un valor al array si no estaba. El filtro por `_id` fija el documento que se modifica o elimina. Para seguir con los ejercicios de consulta después del borrado, se repite la carga inicial.

## Diseñar y observar un índice

```javascript
db.products_practice.createIndex({ "supplier.city": 1, stock: -1 })

db.products_practice.find(
  { "supplier.city": "Vigo", stock: { $gte: 10 } }
).sort({ stock: -1 }).explain("executionStats")
```

Un índice compuesto puede ayudar a filtrar por ciudad y ordenar los productos por existencias. El plan de ejecución muestra si se recorrió un índice o la colección. En una colección pequeña se pueden obtener los mismos resultados por ambos caminos. Para comparar, interesa mirar el número de documentos examinados tras cargar más datos de prueba.

**Actividad.** Se insertan dos productos más y se muestran sus nombres y existencias para una ciudad. Después se decide si la ficha del producto debe guardar una copia de los datos del proveedor o una referencia a un proveedor compartido.
