[Índice de Spring Boot](../index.md) · [Anterior: relaciones](022%20Relaciones%20entre%20entidades%20con%20Hibernate.md) · [Siguiente: Flyway](024%20Migraciones%20con%20Flyway.md)

Una **jerarquía de entidades** se usa cuando varios tipos comparten identidad y estado. En el catálogo, `PhysicalProduct` y `DigitalProduct` son tipos de `CatalogItem`. Los dos heredan el identificador y el nombre. El producto físico añade el peso en gramos y el digital añade el formato del archivo. `@Inheritance` en la clase raíz decide cómo se distribuyen los datos en tablas. [Estrategias de herencia de Jakarta Persistence](https://jakarta.ee/specifications/persistence/3.2/jakarta-persistence-spec-3.2#inheritance)

| Estrategia | Dónde se guardan los datos | Consecuencia al consultar todo el catálogo |
| --- | --- | --- |
| `SINGLE_TABLE` | Una tabla común, con una columna discriminadora que indica el tipo. | Una sola tabla. Las columnas de un subtipo quedan vacías para los demás tipos. |
| `JOINED` | Tabla raíz con campos comunes y una tabla por subtipo. Cada tabla hija comparte la PK con la raíz y la referencia como FK. | Para recuperar los datos específicos se combinan las tablas mediante joins. |
| `TABLE_PER_CLASS` | Una tabla por clase concreta, con sus columnas propias y las heredadas. | Una consulta polimórfica puede requerir uniones entre tablas. |

```mermaid
flowchart TD
    A["CatalogItem: id y name"] --> B["PhysicalProduct: peso en gramos"]
    A --> C["DigitalProduct: format"]
```

## Ejemplo completo con `SINGLE_TABLE`

Cada clase se guarda en el mismo paquete, en su propio fichero. Los identificadores de esta práctica se asignan al construir cada objeto y son únicos en toda la jerarquía. Así se puede probar cualquiera de las tres alternativas con los mismos datos.

```java
import jakarta.persistence.*;

@Entity
@Table(name = "catalog_items")
@Inheritance(strategy = InheritanceType.SINGLE_TABLE)
@DiscriminatorColumn(name = "kind")
public abstract class CatalogItem {
    @Id
    private Long id;

    private String name;

    protected CatalogItem() {}

    protected CatalogItem(Long id, String name) {
        this.id = id;
        this.name = name;
    }
}
```

```java
import jakarta.persistence.*;

@Entity
@DiscriminatorValue("PHYSICAL")
public class PhysicalProduct extends CatalogItem {
    @Column(name = "weight_grams")
    private Integer weightGrams;

    protected PhysicalProduct() {}

    public PhysicalProduct(Long id, String name, int weightGrams) {
        super(id, name);
        this.weightGrams = weightGrams;
    }
}
```

```java
import jakarta.persistence.*;

@Entity
@DiscriminatorValue("DIGITAL")
public class DigitalProduct extends CatalogItem {
    private String format;

    protected DigitalProduct() {}

    public DigitalProduct(Long id, String name, String format) {
        super(id, name);
        this.format = format;
    }
}
```

Al guardar un producto de cada tipo, Hibernate genera filas equivalentes a las siguientes.

| id | name | kind | weight_grams | format |
| --- | --- | --- | --- | --- |
| 1 | A5 Notebook | PHYSICAL | 220 | NULL |
| 2 | Inventory Template | DIGITAL | NULL | XLSX |

El discriminador `kind` indica qué clase Java debe reconstruir Hibernate para cada fila. Una consulta sobre la clase raíz recupera ambos subtipos. Se llama **consulta polimórfica**.

```java
List<CatalogItem> items = em.createQuery(
    "select item from CatalogItem item order by item.id", CatalogItem.class
).getResultList();
```

La primera posición contiene un `PhysicalProduct` y la segunda un `DigitalProduct`. `JpaModelsTest` comprueba ese comportamiento en el catálogo.

## Probar `JOINED` o `TABLE_PER_CLASS`

Las estrategias se prueban por separado cambiando las anotaciones sobre las mismas clases y utilizando una base de prácticas nueva para cada ejecución.

### JOINED

Pon `@Inheritance(strategy = InheritanceType.JOINED)` en la raíz y retira las anotaciones de discriminador. Añade `@Table(name = "physical_products")` a `PhysicalProduct` y `@Table(name = "digital_products")` a `DigitalProduct`.

| Tabla | Filas de ejemplo |
| --- | --- |
| `catalog_items(id, name)` | `(1, 'A5 Notebook')` y `(2, 'Inventory Template')` |
| `physical_products(id, weight_grams)` | `(1, 220)` |
| `digital_products(id, format)` | `(2, 'XLSX')` |

El `id` de cada tabla hija es su clave primaria y referencia la fila de la tabla raíz. Los datos de `PhysicalProduct(1)` se reconstruyen uniendo las dos filas con ID 1.

### TABLE_PER_CLASS

Pon `@Inheritance(strategy = InheritanceType.TABLE_PER_CLASS)` en la raíz abstracta y retira su `@Table` y las anotaciones de discriminador. Mantén en las clases concretas los nombres de tabla del ejemplo anterior.

| Tabla | Fila de ejemplo |
| --- | --- |
| `physical_products(id, name, weight_grams)` | `(1, 'A5 Notebook', 220)` |
| `digital_products(id, name, format)` | `(2, 'Inventory Template', 'XLSX')` |

Cada subtipo guarda sus campos y los heredados en la misma tabla. Para recuperar toda la jerarquía, Hibernate puede reunir las filas con una unión SQL.

El nombre de la estrategia de herencia es **`JOINED`**. La anotación **`@JoinTable`** del [apartado de relaciones](022%20Relaciones%20entre%20entidades%20con%20Hibernate.md) declara la tabla que vincula dos entidades asociadas.

**Actividad.** En una base H2 de prácticas nueva, ejecuta `JpaModelsTest` con cada estrategia y observa el SQL del método `queriesPhysicalAndDigitalProductsTogether`. Para las alternativas, deja que Hibernate genere el esquema temporal con `-Dspring.flyway.enabled=false -Dspring.jpa.hibernate.ddl-auto=create-drop`. Comprueba en qué tabla queda almacenado el nombre en cada caso.
