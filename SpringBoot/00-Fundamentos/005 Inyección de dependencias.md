[Índice de Spring Boot](../index.md) · [Anterior: Beans](004%20Beans.md)

La **inyección de dependencias** consiste en proporcionar a un objeto los colaboradores que necesita. En el catálogo, `ProductService` necesita un repositorio para buscar productos. Declara esa dependencia en su constructor.

## Inyección por constructor

Este es el servicio del [catálogo de ejemplo](003%20Aplicaci%C3%B3n%20de%20ejemplo.md).

```java
@Service
public class ProductService {
    private final ProductRepository repository;

    public ProductService(ProductRepository repository) {
        this.repository = repository;
    }

    public int findStock(long id) {
        return repository.findById(id)
            .map(Product::stock)
            .orElseThrow(() -> new ProductNotFoundException(id));
    }
}
```

En el ejemplo en memoria, `SpringCatalogDemo` inicia el contexto. Al escanear las clases, Spring encuentra `InMemoryProductRepository` mediante `@Repository`. Cuando crea `ProductService`, le pasa ese bean al constructor. El servicio ya tiene el repositorio cuando el controlador llama a `findStock`.

```mermaid
flowchart LR
    R["InMemoryProductRepository"] -->|"Spring lo pasa al constructor"| S["ProductService"]
    S -->|"Spring lo pasa al constructor"| C["ProductController"]
```

Cuando la clase tiene un único constructor, Spring lo utiliza automáticamente. La firma permite identificar las dependencias de la clase y el campo `private final` guarda la referencia que recibió.

En una prueba podemos pasar al mismo constructor un repositorio que devuelva datos preparados para el caso. El servicio conserva su lógica y la prueba puede comprobar qué hace con esos datos. [Pruebas unitarias y MVC](../04-Pruebas/041%20Pruebas%20unitarias%20y%20MVC.md)
