[Índice de Spring Boot](../index.md) · [Siguiente: pruebas](../03-Pruebas/031%20Pruebas%20unitarias%20y%20MVC.md)

**Jakarta Persistence** define cómo se mapean objetos a una base relacional. **Hibernate** implementa esa especificación y genera SQL. **Spring Data JPA** crea implementaciones para nuestras interfaces de repositorio a partir de las APIs de JPA. Sigue siendo útil mirar las tablas, las claves y el SQL que se ejecuta.

Añade el starter Data JPA y H2 según [el capítulo de Maven](../00-Fundamentos/002%20Arquitectura%20de%20un%20proyecto%20Spring%20Boot.md). En `application-dev.properties` configura una base temporal para clase.

```properties
spring.datasource.url=jdbc:h2:mem:inventario;DB_CLOSE_DELAY=-1
spring.datasource.username=sa
spring.jpa.hibernate.ddl-auto=create-drop
spring.jpa.show-sql=true
spring.jpa.open-in-view=false
```

Activa el perfil `dev` con el comando del capítulo de configuración. Los datos de esa base desaparecen al acabar el proceso. Para una base persistente, crea el esquema mediante migraciones, por ejemplo Flyway, y usa `ddl-auto=validate` para comprobarlo. `create` y `create-drop` recrean tablas y se reservan para bases desechables.

## Entidad

Guarda la clase en `es.iesteis.inventario.model`. El constructor protected sin argumentos permite a JPA reconstruir instancias. Al indicar el nombre de la tabla, podemos relacionar de forma directa el código con el SQL.

```java
package es.iesteis.inventario.model;

import jakarta.persistence.*;

@Entity
@Table(name = "productos")
public class Producto {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false, length = 150)
    private String nombre;

    @Column(nullable = false, length = 120)
    private String marca;

    protected Producto() {}

    public Producto(String nombre, String marca) {
        this.nombre = nombre;
        this.marca = marca;
    }

    public Long getId() { return id; }
    public String getNombre() { return nombre; }
    public String getMarca() { return marca; }
}
```

## Repositorio y consultas

`JpaRepository<Producto, Long>` aporta operaciones como `save`, `findById` y `findAll`, además de paginación y ordenación. `findById` devuelve `Optional` para representar la ausencia de una fila.

```java
package es.iesteis.inventario.repository;

import java.util.List;
import es.iesteis.inventario.model.Producto;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

public interface ProductoRepository extends JpaRepository<Producto, Long> {
    List<Producto> findByNombreContainingIgnoreCaseOrderByNombreAsc(String nombre);

    @Query("select l from Producto l where l.marca = :marca order by l.nombre")
    List<Producto> buscarPorMarca(@Param("marca") String marca);
}
```

El primer método se deriva del nombre. La segunda consulta usa **JPQL**, donde `Producto` es la entidad y `marca` es un atributo Java. Una consulta SQL nativa usa nombres de tablas y columnas. En ambas, los parámetros se enlazan por separado.

## Servicio y transacciones

El servicio coordina las operaciones y transforma cada entidad en un DTO de salida. Delimitar la transacción aquí permite que un caso de uso abarque varias operaciones. Spring suministra el repositorio al único constructor.

```java
package es.iesteis.inventario.service;

import java.util.List;
import java.util.Optional;
import es.iesteis.inventario.dto.ProductoEntrada;
import es.iesteis.inventario.dto.ProductoSalida;
import es.iesteis.inventario.model.Producto;
import es.iesteis.inventario.repository.ProductoRepository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
@Transactional(readOnly = true)
public class CatalogoService {
    private final ProductoRepository productos;

    public CatalogoService(ProductoRepository productos) {
        this.productos = productos;
    }

    public List<ProductoSalida> listar(String nombre) {
        return productos.findByNombreContainingIgnoreCaseOrderByNombreAsc(nombre.strip())
            .stream().map(CatalogoService::salida).toList();
    }

    public Optional<ProductoSalida> buscar(Long id) {
        return productos.findById(id).map(CatalogoService::salida);
    }

    @Transactional
    public ProductoSalida crear(ProductoEntrada entrada) {
        var producto = new Producto(entrada.nombre().strip(), entrada.marca().strip());
        return salida(productos.save(producto));
    }

    private static ProductoSalida salida(Producto producto) {
        return new ProductoSalida(producto.getId(), producto.getNombre(), producto.getMarca());
    }
}
```

## Relaciones y rendimiento

Si más adelante `Fabricante` tiene identidad y datos propios, se puede sustituir el atributo `marca` por una asociación `@ManyToOne(fetch = FetchType.LAZY)` en el atributo `fabricante` de `Producto`. La clave foránea quedará en la tabla de productos. Si necesitas navegar en sentido contrario, añade una colección con `@OneToMany(mappedBy = "fabricante")`. `mappedBy` indica el atributo Java que gestiona la asociación.

Una relación `@OneToOne` suele apoyarse en una clave foránea única. Una `@ManyToMany` suele usar una tabla intermedia. Si esa tabla guarda datos propios, como la fecha de alta de una colaboración, modela la asociación como otra entidad.

Una consulta que recupera veinte productos y luego carga cada fabricante por separado puede generar el problema **N+1**. Observa el SQL y elige para cada caso un `join fetch`, un grafo de entidades o una proyección. Diseña en el servicio qué campos leer y devolver. Aplica cascadas según el ciclo de vida real de las entidades. Borrar un producto jamás debería borrar a un fabricante compartido.

**Práctica.** Arranca el perfil `dev`, crea dos productos con el POST del [capítulo REST](../01-Web/012%20API%20REST%20y%20validaci%C3%B3n.md), filtra por nombre y prueba un ID inexistente. Revisa el SQL de inserción y búsqueda. Como ampliación, añade PUT y DELETE y comprueba qué ocurre al pedir un producto borrado.
