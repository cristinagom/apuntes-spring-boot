[Índice de Spring Boot](../index.md) · [Modelo SQL para comparar](../02-SQL/021%20Spring%20Data%20JPA%20y%20SQL.md)

En la versión SQL del catálogo, los productos son filas. En MongoDB, los productos pueden ser documentos BSON guardados en una colección. El documento puede contener listas y objetos. Modela según cómo se consultan y cambian los datos.

| Decisión | Cuándo encaja | Ejemplo |
| --- | --- | --- |
| Embeber datos | Se leen con el producto, tienen tamaño acotado y comparten su ciclo de vida | Etiquetas o dimensiones del producto |
| Referenciar por ID | Muchos productos comparten la misma información y esta cambia de forma independiente | Fabricante con datos de contacto y catálogo propio |

Prueba este ejemplo en otro proyecto generado con las mismas versiones y añade `spring-boot-starter-data-mongodb`. Usa una instancia local MongoDB en el puerto 27017 o configura `MONGODB_URI` para tu entorno de prácticas.

```properties
spring.mongodb.uri=${MONGODB_URI:mongodb://localhost:27017/inventario}
```

En Boot 4 la configuración de conexión usa `spring.mongodb.uri`. Los tutoriales de Boot 3 suelen mostrar `spring.data.mongodb.uri`.

## Guardar y buscar documentos

Crea `ProductoDocumento.java` y `ProductoDocumentoRepository.java` por separado. En este modelo `@Document` indica la colección y `@Id` se corresponde con el campo BSON `_id`.

```java
import java.util.List;
import org.springframework.data.annotation.Id;
import org.springframework.data.mongodb.core.mapping.Document;

@Document(collection = "productos")
public record ProductoDocumento(
    @Id String id,
    String nombre,
    String marca,
    List<String> etiquetas
) {}
```

```java
import java.util.List;
import org.springframework.data.mongodb.repository.MongoRepository;

public interface ProductoDocumentoRepository
        extends MongoRepository<ProductoDocumento, String> {
    List<ProductoDocumento> findByEtiquetasContaining(String etiqueta);
}
```

Desde un servicio que reciba el repositorio por constructor, guarda un documento con `repositorio.save(new ProductoDocumento(null, "Cuaderno A5", "Papel Norte", List.of("papeleria")))`. Comprueba que la instancia que devuelve `save` tiene un ID. Ejecuta `findByEtiquetasContaining("papeleria")` y compara los resultados.

Conéctate con `mongosh` y comprueba los documentos directamente.

```javascript
use inventario
db.productos.find({ etiquetas: "papeleria" }, { nombre: 1, _id: 0 })
db.productos.createIndex({ etiquetas: 1 })
db.productos.find({ etiquetas: "papeleria" }).explain("executionStats")
```

El índice facilita consultas por género en colecciones grandes. En una colección pequeña, el planificador puede elegir un recorrido completo. Para consultas dinámicas, proyecciones o actualizaciones concretas, inyecta `MongoTemplate` en el constructor. Por ejemplo, `Query.query(Criteria.where("etiquetas").is("papeleria"))` permite construir el filtro desde Java y pasarlo a `mongoTemplate.find(consulta, ProductoDocumento.class)`.

**Práctica.** Se añaden las dimensiones como objeto embebido y se crea otro producto con dos etiquetas. Se consulta por una etiqueta y una dimensión. Después se decide cómo representar a un fabricante cuando su teléfono debe actualizarse para todos los productos que lo comparten.

[Siguiente: consultas e índices en MongoDB](042%20Consultas%20e%20%C3%ADndices%20en%20MongoDB.md).
