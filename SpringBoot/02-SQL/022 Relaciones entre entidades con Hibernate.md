[Índice de Spring Boot](../index.md) · [Entidades y repositorios](021%20Spring%20Data%20JPA%20y%20SQL.md) · [Siguiente: herencia](023%20Jerarqu%C3%ADas%20de%20entidades%20con%20JPA.md)

JPA define las anotaciones de mapeo. Hibernate es el proveedor que las interpreta en este proyecto y traduce las operaciones a SQL. Para diseñar una relación resulta útil dibujar primero las tablas y decidir dónde vive la clave foránea.

| Cardinalidad | Ejemplo | Cómo se almacena |
| --- | --- | --- |
| Uno a uno (1:1) | Un producto puede tener una ficha técnica. | Clave foránea única en la ficha. |
| Uno a muchos (1:N) | Un fabricante tiene varios productos y cada uno tiene un fabricante. | Clave foránea en la tabla del lado N. |
| Muchos a muchos (N:M) | Varios productos comparten varias categorías. | Una tabla intermedia con dos claves foráneas. |

El lado propietario es el que escribe el vínculo en la base de datos. El atributo `mappedBy`, cuando existe, apunta al **nombre del atributo Java del lado propietario**. [Relaciones en Jakarta Persistence](https://jakarta.ee/specifications/persistence/3.2/jakarta-persistence-spec-3.2#entity-relationships)

## Uno a uno. Producto y ficha técnica

Cada `ProductDetails` pertenece a un `Product`. Un producto puede existir antes de que se redacte su ficha técnica. En SQL, `product_details.product_id` referencia `products.id` y tiene una restricción `UNIQUE`. Esa restricción impide que dos fichas apunten al mismo producto.

```mermaid
erDiagram
    PRODUCTS ||--o| PRODUCT_DETAILS : has
    PRODUCTS {
        bigint id PK
    }
    PRODUCT_DETAILS {
        bigint id PK
        bigint product_id FK, UK
        varchar description
    }
```

En `ProductDetails` se declara el lado propietario. Este es el atributo de la entidad del catálogo.

```java
@OneToOne(optional = false)
@JoinColumn(name = "product_id", nullable = false, unique = true)
private Product product;
```

`optional = false` expresa que la ficha siempre necesita un producto. `nullable = false` y `unique = true` describen las restricciones de la columna. En el catálogo esas restricciones están también en la [migración que crea la tabla](024%20Migraciones%20con%20Flyway.md#las-migraciones-del-catálogo).

En una transacción con un `EntityManager em`, se guarda primero el producto y después su ficha.

```java
var product = new Product("A6 Notebook", "North Paper");
em.persist(product);
em.persist(new ProductDetails(product, "Lined pages"));
```

La asociación del catálogo es unidireccional y se puede recorrer desde la ficha al producto. Si hace falta navegar también desde `Product` a su ficha, se añade en `Product` un campo `ProductDetails details` con `@OneToOne(mappedBy = "product")`. En una asociación bidireccional conviene actualizar ambas referencias en memoria.

## Uno a muchos. Fabricante y productos

Un fabricante produce muchos productos. Cada producto tiene un fabricante. La columna `manufacturer_id` está en la tabla de productos, por tanto **el lado `@ManyToOne` es el propietario** de esta relación. La colección del fabricante usa `mappedBy = "manufacturer"`, que señala el nombre del atributo Java de la otra clase.

```mermaid
erDiagram
    MANUFACTURERS ||--o{ RELATED_PRODUCTS : fabrica
    MANUFACTURERS {
        bigint id PK
        varchar name
    }
    RELATED_PRODUCTS {
        bigint id PK
        varchar name
        bigint manufacturer_id FK
    }
```

El ejemplo es independiente del `Product` de la nota anterior. Cada clase se guarda en su propio archivo del mismo paquete. El atributo `categories` del producto se utiliza en el ejemplo siguiente.

```java
import jakarta.persistence.*;
import java.util.ArrayList;
import java.util.List;

@Entity
@Table(name = "manufacturers")
public class Manufacturer {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    private String name;

    @OneToMany(mappedBy = "manufacturer")
    private List<RelatedProduct> products = new ArrayList<>();

    protected Manufacturer() {}

    public Manufacturer(String name) {
        this.name = name;
    }

    public RelatedProduct addProduct(String name) {
        var product = new RelatedProduct(name, this);
        products.add(product);
        return product;
    }
}
```

```java
import jakarta.persistence.*;
import java.util.HashSet;
import java.util.Set;

@Entity
@Table(name = "related_products")
public class RelatedProduct {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    private String name;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "manufacturer_id", nullable = false)
    private Manufacturer manufacturer;

    @ManyToMany
    @JoinTable(name = "product_category",
        joinColumns = @JoinColumn(name = "product_id"),
        inverseJoinColumns = @JoinColumn(name = "category_id"))
    private Set<Category> categories = new HashSet<>();

    protected RelatedProduct() {}

    RelatedProduct(String name, Manufacturer manufacturer) {
        this.name = name;
        this.manufacturer = manufacturer;
    }

    public void addCategory(Category category) {
        categories.add(category);
    }
}
```

El método `addProduct` deja conectados los dos lados en memoria. En una transacción se hace persistente primero el fabricante y luego el producto. Esta práctica guarda cada entidad explícitamente, porque la colección carece de una cascada de persistencia.

Si `North Paper` tiene el ID 7, las filas de `A5 Notebook` y `Recycled Folder` pueden tener ambas `manufacturer_id = 7`. Cada producto guarda una sola clave foránea. La colección `Manufacturer.products` permite consultar todos esos productos desde el fabricante.

## Muchos a muchos. Productos y categorías

Un producto admite varias categorías y una categoría admite varios productos. `@JoinTable` representa esos vínculos mediante una tabla intermedia. Este ejemplo es unidireccional. Solo `RelatedProduct` mantiene la colección.

```mermaid
erDiagram
    RELATED_PRODUCTS ||--o{ PRODUCT_CATEGORY : tiene
    CATEGORIES ||--o{ PRODUCT_CATEGORY : clasifica
    PRODUCT_CATEGORY {
        bigint product_id FK
        bigint category_id FK
    }
```

```java
import jakarta.persistence.*;

@Entity
@Table(name = "categories")
public class Category {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    private String name;

    protected Category() {}

    public Category(String name) {
        this.name = name;
    }
}
```

Ejemplo dentro de una transacción con un `EntityManager em` disponible.

```java
var manufacturer = new Manufacturer("North Paper");
var stationery = new Category("Stationery");
em.persist(manufacturer);
em.persist(stationery);

var product = manufacturer.addProduct("A5 Notebook");
product.addCategory(stationery);
em.persist(product);
```

El vínculo se inserta en `product_category` al sincronizar la transacción. Si los requisitos exigen guardar datos del vínculo, como fecha o posición, conviene representar la tabla intermedia como una entidad propia con dos asociaciones `@ManyToOne`. Una categoría puede ser compartida, por lo que su ciclo de vida se gestiona de forma independiente.

Si el producto 11 pertenece a las categorías 3 y 4 y el producto 12 también pertenece a la 3, la tabla intermedia guarda tres pares `(11, 3)`, `(11, 4)` y `(12, 3)`. Su clave primaria está formada por las dos columnas. En `@JoinTable`, `joinColumns` señala la columna del producto y `inverseJoinColumns` la de la categoría.

## Carga de relaciones y consultas N+1

Con `FetchType.LAZY`, al recuperar un `RelatedProduct`, Hibernate puede aplazar la carga de su `Manufacturer` hasta que necesitemos sus datos. Si una consulta recupera veinte productos y después se accede a cada fabricante por separado, pueden aparecer consultas adicionales. A este patrón se le llama **N+1**. Para un caso de uso que siempre requiere los fabricantes, podemos pedirlos explícitamente en la misma consulta JPQL.

```jpql
select p from RelatedProduct p join fetch p.manufacturer
```

Usa las cascadas según el ciclo de vida de cada entidad. En el catálogo, fabricantes y categorías pueden ser compartidos. Se guardan de forma independiente y eliminar un producto conserva sus fabricantes y categorías.

## Qué comprobar al probarlo

- Una segunda ficha para el mismo producto viola la restricción única de `product_id`.
- El valor de `manufacturer_id` del producto apunta al identificador del fabricante.
- Dos productos pueden compartir una categoría y producen dos vínculos distintos.
- `JpaModelsTest` prueba la ficha única y recorre el vínculo entre fabricante, producto y categoría con una consulta JPQL.
