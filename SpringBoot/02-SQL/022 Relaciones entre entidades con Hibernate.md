[Índice de Spring Boot](../index.md) · [Entidades y repositorios](021%20Spring%20Data%20JPA%20y%20SQL.md) · [Siguiente: herencia](023%20Jerarqu%C3%ADas%20de%20entidades%20con%20JPA.md)

JPA define las anotaciones de mapeo. Hibernate es el proveedor que las interpreta en este proyecto y traduce las operaciones a SQL. Para diseñar una relación resulta útil dibujar primero las tablas y decidir dónde vive la clave foránea.

## Uno a muchos. Fabricante y productos

Un fabricante produce muchos productos. Cada producto tiene un fabricante. La columna `fabricante_id` está en la tabla de productos, por tanto **el lado `@ManyToOne` es el propietario** de esta relación. La colección del fabricante usa `mappedBy = "fabricante"`, que señala el nombre del atributo Java de la otra clase.

```mermaid
erDiagram
    FABRICANTES ||--o{ PRODUCTOS_RELACION : fabrica
    FABRICANTES {
        bigint id PK
        varchar nombre
    }
    PRODUCTOS_RELACION {
        bigint id PK
        varchar nombre
        bigint fabricante_id FK
    }
```

El ejemplo es independiente del `Producto` de la nota anterior. Cada clase se guarda en su propio archivo del mismo paquete. El atributo `categorias` del producto se utiliza en el ejemplo siguiente.

```java
import jakarta.persistence.*;
import java.util.ArrayList;
import java.util.List;

@Entity
@Table(name = "fabricantes")
public class Fabricante {
    @Id @GeneratedValue
    private Long id;

    private String nombre;

    @OneToMany(mappedBy = "fabricante")
    private List<ProductoRelacionado> productos = new ArrayList<>();

    protected Fabricante() {}

    public Fabricante(String nombre) {
        this.nombre = nombre;
    }

    public ProductoRelacionado incorporar(String nombre) {
        var producto = new ProductoRelacionado(nombre, this);
        productos.add(producto);
        return producto;
    }
}
```

```java
import jakarta.persistence.*;
import java.util.HashSet;
import java.util.Set;

@Entity
@Table(name = "productos_relacion")
public class ProductoRelacionado {
    @Id @GeneratedValue
    private Long id;

    private String nombre;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "fabricante_id", nullable = false)
    private Fabricante fabricante;

    @ManyToMany
    @JoinTable(name = "producto_categoria",
        joinColumns = @JoinColumn(name = "producto_id"),
        inverseJoinColumns = @JoinColumn(name = "categoria_id"))
    private Set<Categoria> categorias = new HashSet<>();

    protected ProductoRelacionado() {}

    ProductoRelacionado(String nombre, Fabricante fabricante) {
        this.nombre = nombre;
        this.fabricante = fabricante;
    }

    public void clasificar(Categoria categoria) {
        categorias.add(categoria);
    }
}
```

El método `incorporar` deja conectados los dos lados en memoria. En una transacción se hace persistente primero el fabricante y luego el producto. Esta práctica guarda cada entidad explícitamente, porque la colección carece de una cascada de persistencia.

## Muchos a muchos. Productos y categorías

Un producto admite varias categorías y una categoría admite varios productos. `@JoinTable` representa esos vínculos mediante una tabla intermedia. Este ejemplo es unidireccional. Solo `ProductoRelacionado` mantiene la colección.

```mermaid
erDiagram
    PRODUCTOS_RELACION ||--o{ PRODUCTO_CATEGORIA : tiene
    CATEGORIAS ||--o{ PRODUCTO_CATEGORIA : clasifica
    PRODUCTO_CATEGORIA {
        bigint producto_id FK
        bigint categoria_id FK
    }
```

```java
import jakarta.persistence.*;

@Entity
@Table(name = "categorias")
public class Categoria {
    @Id @GeneratedValue
    private Long id;

    private String nombre;

    protected Categoria() {}

    public Categoria(String nombre) {
        this.nombre = nombre;
    }
}
```

Ejemplo dentro de una transacción con un `EntityManager em` disponible.

```java
var fabricante = new Fabricante("Papel Norte");
var papeleria = new Categoria("Papelería");
em.persist(fabricante);
em.persist(papeleria);

var producto = fabricante.incorporar("Cuaderno A5");
producto.clasificar(papeleria);
em.persist(producto);
```

El vínculo se inserta en `producto_categoria` al sincronizar la transacción. Si los requisitos exigen guardar datos del vínculo, como fecha o posición, conviene representar la tabla intermedia como una entidad propia con dos asociaciones `@ManyToOne`. Una categoría puede ser compartida, por lo que su ciclo de vida se gestiona de forma independiente.

## Qué comprobar al probarlo

- El valor de `fabricante_id` del producto apunta al identificador del fabricante.
- Dos productos pueden compartir una categoría y producen dos vínculos distintos.
- Una colección que se carga al acceder a ella puede generar consultas adicionales. El registro SQL ayuda a detectar el patrón N+1 descrito en la [introducción a JPA](021%20Spring%20Data%20JPA%20y%20SQL.md).
