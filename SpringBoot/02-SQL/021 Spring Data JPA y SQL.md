[Índice de Spring Boot](../index.md) · [Siguiente: relaciones](022%20Relaciones%20entre%20entidades%20con%20Hibernate.md)

**Spring Data JPA** permite trabajar con una base de datos relacional mediante interfaces de repositorio. En el catálogo declaramos `ProductRepository` y Spring Data crea la implementación que se inyecta en `CatalogService`. **Jakarta Persistence (JPA)** define el mapeo entre los objetos y la base de datos. **Hibernate** implementa JPA y ejecuta el SQL para guardar y recuperar esos objetos. El proyecto incorpora este soporte con `spring-boot-starter-data-jpa`. [Definición de repositorios de Spring Data](https://docs.spring.io/spring-data/jpa/reference/repositories/definition.html)

## Qué es una entidad

Una **entidad** es una clase Java que JPA puede persistir y que tiene una identidad propia. En el catálogo, `Product` se mapea a la tabla `products`. Cada instancia guardada corresponde a una fila y su `id` identifica el mismo producto aunque cambien su nombre o su marca. [Entidades e identidad en Jakarta Persistence](https://jakarta.ee/specifications/persistence/3.2/jakarta-persistence-spec-3.2#entities)

```java
package es.iesteis.inventory.model;

import jakarta.persistence.*;

@Entity
@Table(name = "products")
public class Product {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false, length = 150)
    private String name;

    @Column(nullable = false, length = 120)
    private String brand;

    protected Product() {}

    public Product(String name, String brand) {
        this.name = name;
        this.brand = brand;
    }

    public Long getId() { return id; }
    public String getName() { return name; }
    public String getBrand() { return brand; }
}
```

| Anotación | Qué indica en este ejemplo |
| --- | --- |
| `@Entity` | JPA reconoce `Product` como una entidad. |
| `@Table(name = "products")` | Las instancias se guardan en la tabla `products`. |
| `@Id` | El campo `id` representa la clave primaria. |
| `@GeneratedValue(strategy = GenerationType.IDENTITY)` | La base de datos asigna el identificador al insertar la fila. |
| `@Column(nullable = false, length = 150)` | La columna `name` se mapea con longitud 150 y sin valores nulos. |

El constructor `protected Product()` permite a JPA reconstruir la entidad al leerla. El constructor con `name` y `brand` permite crearla desde el servicio antes de guardarla.

## JpaRepository o CrudRepository

En el catálogo de productos se extiende la interfaz `JpaRepository<Product, Long>`. Así tenemos las operaciones CRUD, listados como `List` y paginación con `Pageable`. `Product` es la entidad y `Long` es el tipo de su identificador.

| Interfaz | Qué ofrece |
| --- | --- |
| `CrudRepository<Product, Long>` | Operaciones básicas como `save`, `findById`, `findAll` y `deleteById`. `findAll()` devuelve un `Iterable<Product>`. Es suficiente para un contrato CRUD pequeño. |
| `JpaRepository<Product, Long>` | Incluye esas operaciones, devuelve una `List<Product>` en `findAll()` y añade paginación, ordenación y operaciones de JPA como `flush()`. |

Las consultas derivadas y `@Query` se pueden declarar con cualquiera de las dos interfaces en un repositorio de Spring Data JPA. Escribimos `extends` porque `ProductRepository` también es una interfaz. Spring Data crea su implementación. [API de JpaRepository](https://docs.spring.io/spring-data/jpa/reference/api/java/org/springframework/data/jpa/repository/JpaRepository.html)

```java
public interface ProductRepository extends JpaRepository<Product, Long> {
}
```

Por ejemplo, `repository.save(new Product("A5 Notebook", "North Paper"))` guarda un producto. `repository.findById(id)` devuelve un `Optional<Product>`, que estará vacío si el identificador no existe.

## Consultas derivadas del nombre del método

Spring Data interpreta el nombre del método y construye la consulta. En `findByNameAndBrand`, `findBy` abre la búsqueda, `Name` y `Brand` corresponden a los atributos Java `name` y `brand`, y `And` exige las dos condiciones. Los argumentos se pasan en el mismo orden que las condiciones. Si otra entidad tuviera atributos `firstname` y `lastname`, la firma seguiría la misma regla con `findByFirstnameAndLastname`. Para atributos escritos como `firstName` y `lastName`, el método sería `findByFirstNameAndLastName`. [JPA Query Methods, documentación de Spring Data](https://docs.spring.io/spring-data/jpa/reference/jpa/query-methods.html)

| Convención | Ejemplo | Qué consulta |
| --- | --- | --- |
| `findBy` + atributo | `findByBrand(brand)` | Marca igual al argumento. |
| `And` / `Or` | `findByNameAndBrand(name, brand)` | Ambas condiciones. Con `Or` basta que se cumpla una. |
| `Containing` / `StartingWith` | `findByNameContaining(name)` | El nombre contiene el texto. `StartingWith` busca por prefijo. |
| `IgnoreCase` | `findByBrandIgnoreCase(brand)` | Compara la marca sin distinguir mayúsculas y minúsculas. |
| `OrderBy` + atributo + `Asc` o `Desc` | `findByBrandOrderByNameAsc(brand)` | Filtra por marca y ordena por nombre de la A a la Z. |
| `existsBy` / `countBy` | `existsByName(name)` | Devuelve si existe algún resultado. `countByName` devuelve cuántos hay. |

Estos tres métodos están en `ProductRepository`. El primero es el que utiliza la búsqueda del catálogo web.

```java
List<Product> findByNameContainingIgnoreCaseOrderByNameAsc(String name);
List<Product> findByNameAndBrand(String name, String brand);
List<Product> findByBrandOrderByNameAsc(String brand);
```

`findByNameContainingIgnoreCaseOrderByNameAsc("notebook")` encuentra `A5 Notebook` y ordena los resultados por nombre. Los nombres se construyen a partir de las propiedades de la entidad. Si escribes una propiedad inexistente, Spring Data normalmente detecta el error al crear el repositorio.

## Consultas JPQL con @Query

**JPQL** escribe la consulta en términos de entidades y atributos Java. Es una opción cómoda cuando el razonamiento se lee mejor en una consulta explícita. Este método del catálogo devuelve los mismos resultados que `findByBrandOrderByNameAsc`.

```java
@Query("select p from Product p where p.brand = :brand order by p.name")
List<Product> findByBrandWithJpql(@Param("brand") String brand);
```

`Product` es el nombre de la entidad, `p` es su alias y `p.brand` es su atributo. `@Param("brand")` enlaza el argumento con `:brand`. Hibernate traduce la consulta a SQL. [Consultas declaradas con @Query](https://docs.spring.io/spring-data/jpa/reference/jpa/query-methods.html#jpa.query-methods.at-query)

### Ejemplo JPQL con dos JOIN

Queremos listar los nombres de los productos de `North Paper` que pertenecen a la categoría `Stationery`. En `RelatedProductRepository`, el primer `JOIN` recorre `Manufacturer.products` y da a cada producto el alias `product`. El segundo recorre `product.categories` y da a cada categoría el alias `category`.

```java
@Query("""
    select distinct product.name
    from Manufacturer manufacturer
    join manufacturer.products product
    join product.categories category
    where manufacturer.name = :manufacturerName and category.name = :categoryName
    order by product.name
    """)
List<String> findProductNamesByManufacturerAndCategory(
    @Param("manufacturerName") String manufacturerName,
    @Param("categoryName") String categoryName);
```

Los dos `JOIN` son internos y requieren que estén presentes ambos vínculos. `select distinct product.name` devuelve nombres sin duplicados. Hibernate usa las claves foráneas y la tabla intermedia a partir del mapeo JPA. En `JpaModelsTest`, la llamada con `"North Paper"` y `"Stationery"` devuelve `["A5 Notebook"]`. [Fabricantes y categorías en el tema 022](022%20Relaciones%20entre%20entidades%20con%20Hibernate.md)

## Consultas SQL nativas

Una **consulta nativa** usa el SQL del motor de base de datos. Aquí `products` es el nombre de la tabla y `id`, `name` y `brand` son columnas. Puede resultar útil cuando se necesita una función o una característica propia del motor.

```java
@Query(value = """
    select p.id, p.name, p.brand
    from products p
    where p.brand = :brand
    order by p.name
    """, nativeQuery = true)
List<Product> findByBrandWithSql(@Param("brand") String brand);
```

El catálogo selecciona todas las columnas necesarias para reconstruir `Product`. El parámetro se enlaza con `@Param`. Spring Data JPA también ofrece `@NativeQuery` para declarar SQL nativo. [Consultas nativas de Spring Data JPA](https://docs.spring.io/spring-data/jpa/reference/jpa/query-methods.html#jpa.query-methods.at-query.native)

**Práctica.** En `ProductRepositoryTest`, comprueba que la búsqueda derivada, JPQL y SQL devuelven los mismos productos para `North Paper`. Cambia la marca o añade un segundo producto con el mismo nombre y comprueba el efecto de `findByNameAndBrand`.

[Relaciones entre entidades](022%20Relaciones%20entre%20entidades%20con%20Hibernate.md) · [Jerarquías con JPA](023%20Jerarqu%C3%ADas%20de%20entidades%20con%20JPA.md) · [Migraciones con Flyway](024%20Migraciones%20con%20Flyway.md)
