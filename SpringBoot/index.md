# Spring Boot

Apuntes de Acceso a Datos para 2.º de DAM. Los ejemplos usan **Spring Boot 4.2.0, Java 25 y Maven Wrapper**. El proyecto que enlaza los capítulos es un catálogo de productos.

## 00 Fundamentos

- [001 Qué es Spring](00-Fundamentos/001%20Qu%C3%A9%20es%20Spring.md)
- [002 Arquitectura de un proyecto Spring Boot](00-Fundamentos/002%20Arquitectura%20de%20un%20proyecto%20Spring%20Boot.md)
- [003 Capas y modelo](00-Fundamentos/003%20Capas%20y%20modelo.md)
- [004 Beans y contenedor](00-Fundamentos/004%20Beans%20y%20contenedor.md)
- [005 Inyección de dependencias](00-Fundamentos/005%20Inyecci%C3%B3n%20de%20dependencias.md)
- [006 DTO y mapeadores](00-Fundamentos/006%20DTO%20y%20mapeadores.md)
- [007 Gestión de excepciones](00-Fundamentos/007%20Gesti%C3%B3n%20de%20excepciones.md)
- [008 Flujo de una petición POST](00-Fundamentos/008%20Flujo%20de%20una%20petici%C3%B3n%20POST.md)

## 01 Web

- [010 Spring MVC y datos de la petición](01-Web/010%20Spring%20MVC%20y%20datos%20de%20la%20petici%C3%B3n.md)
- [011 Thymeleaf y formularios](01-Web/011%20Thymeleaf%20y%20formularios.md)
- [012 API REST y validación](01-Web/012%20API%20REST%20y%20validaci%C3%B3n.md)
- [013 CSS y Tailwind](01-Web/013%20CSS%20y%20Tailwind.md)
- [014 OpenAPI y Swagger UI](01-Web/014%20OpenAPI%20y%20Swagger%20UI.md)

## 02 SQL

- [021 Spring Data JPA y SQL](02-SQL/021%20Spring%20Data%20JPA%20y%20SQL.md)
- [022 Relaciones entre entidades con Hibernate](02-SQL/022%20Relaciones%20entre%20entidades%20con%20Hibernate.md)
- [023 Jerarquías de entidades con JPA](02-SQL/023%20Jerarqu%C3%ADas%20de%20entidades%20con%20JPA.md)

## 03 Pruebas

- [031 Pruebas unitarias y MVC](03-Pruebas/031%20Pruebas%20unitarias%20y%20MVC.md)
- [032 Pruebas de integración](03-Pruebas/032%20Pruebas%20de%20integraci%C3%B3n.md)
- [033 Pruebas de extremo a extremo](03-Pruebas/033%20Pruebas%20de%20extremo%20a%20extremo.md)

## 04 NoSQL

- [041 MongoDB con Spring Data](04-NoSQL/041%20MongoDB%20con%20Spring%20Data.md)
- [042 Consultas e índices en MongoDB](04-NoSQL/042%20Consultas%20e%20%C3%ADndices%20en%20MongoDB.md)

## 05 Despliegue

- [051 Despliegue en AWS](05-Despliegue/051%20Despliegue%20en%20AWS.md)
- [052 Docker con Spring Boot](05-Despliegue/052%20Docker%20con%20Spring%20Boot.md)

## 06 Ampliaciones

- [061 Spring Security y GraphQL](06-Ampliaciones/061%20Spring%20Security%20y%20GraphQL.md)
- [062 Patrones de diseño en Java](06-Ampliaciones/062%20Patrones%20de%20dise%C3%B1o%20en%20Java.md)
- [063 Principios SOLID en Java](06-Ampliaciones/063%20Principios%20SOLID%20en%20Java.md)
- [064 Tipos de API web](06-Ampliaciones/064%20Tipos%20de%20API%20web.md)
- [065 Testing en Java](06-Ampliaciones/065%20Testing%20en%20Java.md)

## Repaso

- En el arranque, el contenedor de Spring registra los componentes y suministra las dependencias requeridas por sus constructores.
- En la capa web, el navegador puede recibir una página renderizada por Thymeleaf. Los clientes de la API reciben datos y códigos HTTP.
- La validación de entrada comprueba forma y límites. El servicio aplica las reglas del catálogo.
- JPA mapea objetos a tablas. Spring Data MongoDB trabaja con documentos y colecciones. Los dos enfoques requieren diseñar consultas e índices.
- Las pruebas unitarias, web y de persistencia cubren comportamientos distintos. El JAR reúne lo necesario para arrancar en la plataforma Java de despliegue.
