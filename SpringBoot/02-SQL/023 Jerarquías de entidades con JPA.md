[Índice de Spring Boot](../index.md) · [Anterior: relaciones](022%20Relaciones%20entre%20entidades%20con%20Hibernate.md)

El catálogo distingue entre **productos físicos** y **productos digitales**. Los dos tienen identificador y nombre. El producto físico tiene un peso en gramos y el digital tiene un formato de archivo. JPA ofrece tres formas de distribuir esa jerarquía en tablas.

| Estrategia | Dónde se guardan los datos | Consecuencia al consultar todo el catálogo |
| --- | --- | --- |
| `SINGLE_TABLE` | Una tabla común, con una columna discriminadora que indica el tipo. | Una sola tabla. Las columnas de un subtipo quedan vacías para los demás tipos. |
| `JOINED` | Tabla raíz con campos comunes y una tabla por subtipo. Cada tabla hija comparte la PK con la raíz y la referencia como FK. | Para recuperar los datos específicos se combinan las tablas mediante joins. |
| `TABLE_PER_CLASS` | Una tabla por clase concreta, con sus columnas propias y las heredadas. | Una consulta polimórfica puede requerir uniones entre tablas. |

```mermaid
flowchart TD
    A["MaterialCatalogo: id y nombre"] --> B["ProductoFisico: peso en gramos"]
    A --> C["ProductoDigital: formato"]
```

## Ejemplo completo con `SINGLE_TABLE`

Cada clase se guarda en el mismo paquete, en su propio fichero. Los identificadores de esta práctica se asignan al construir cada objeto y son únicos en toda la jerarquía. Así se puede probar cualquiera de las tres alternativas con los mismos datos.

```java
import jakarta.persistence.*;

@Entity
@Table(name = "material_catalogo")
@Inheritance(strategy = InheritanceType.SINGLE_TABLE)
@DiscriminatorColumn(name = "tipo")
public abstract class MaterialCatalogo {
    @Id
    private Long id;

    private String nombre;

    protected MaterialCatalogo() {}

    protected MaterialCatalogo(Long id, String nombre) {
        this.id = id;
        this.nombre = nombre;
    }
}
```

```java
import jakarta.persistence.*;

@Entity
@DiscriminatorValue("FISICO")
public class ProductoFisico extends MaterialCatalogo {
    @Column(name = "peso_gramos")
    private Integer pesoGramos;

    protected ProductoFisico() {}

    public ProductoFisico(Long id, String nombre, int pesoGramos) {
        super(id, nombre);
        this.pesoGramos = pesoGramos;
    }
}
```

```java
import jakarta.persistence.*;

@Entity
@DiscriminatorValue("DIGITAL")
public class ProductoDigital extends MaterialCatalogo {
    private String formato;

    protected ProductoDigital() {}

    public ProductoDigital(Long id, String nombre, String formato) {
        super(id, nombre);
        this.formato = formato;
    }
}
```

Al guardar un producto de cada tipo, Hibernate genera filas equivalentes a las siguientes.

| id | nombre | tipo | peso_gramos | formato |
| --- | --- | --- | --- | --- |
| 1 | Cuaderno A5 | FISICO | 220 | NULL |
| 2 | Plantilla de inventario | DIGITAL | NULL | XLSX |

## Probar `JOINED` o `TABLE_PER_CLASS`

Las estrategias se prueban por separado cambiando las anotaciones sobre las mismas clases y utilizando una base de prácticas nueva para cada ejecución.

- **JOINED.** La clase raíz usa `@Inheritance(strategy = InheritanceType.JOINED)`. Se retiran las anotaciones de discriminador del ejemplo y se añade `@Table(name = "productos_fisicos")` a `ProductoFisico` y `@Table(name = "productos_digitales")` a `ProductoDigital`. La raíz conserva `material_catalogo(id, nombre)`. Las tablas hijas guardan `(id, peso_gramos)` y `(id, formato)`.
- **TABLE_PER_CLASS.** La clase raíz usa `@Inheritance(strategy = InheritanceType.TABLE_PER_CLASS)`. En esta variante, la raíz abstracta se deja sin `@Table` y sin discriminador. Las dos clases concretas conservan sus nombres de tabla y se retiran sus `@DiscriminatorValue`. Cada tabla guarda `id`, `nombre` y su campo específico.

El nombre de la estrategia de herencia es **`JOINED`**. La anotación **`@JoinTable`** del [apartado de relaciones](022%20Relaciones%20entre%20entidades%20con%20Hibernate.md) declara la tabla que vincula dos entidades asociadas.

**Actividad.** Se persisten dos materiales con identificadores distintos. Después se dibujan las tablas resultantes de cada estrategia y se comprueba dónde queda almacenado el nombre. El registro SQL permite comparar las inserciones y las consultas.
