# Project Structure Overview

This document outlines the core structure and responsibilities of key classes in the project. Each class plays a role in managing database migrations, interacting with models, and handling various database-related operations.

## Table of Contents

1. [Overview](#overview)
2. [Classes](#classes)
    1. [BaseModel](#basemodel)
    2. [Field](#field)
    3. [FieldInfo](#fieldinfo)
    4. [Relationship](#relationship)
    5. [BaseManagerInterface](#basemanagerinterface)
    6. [Session](#session)
    7. [MigrationManager](#migrationmanager)
    8. [SchemaIntrospector](#schemaintrospector)
    9. [MigrationIntrospector](#migrationintrospector)
    10. [ProjectState](#projectstate)
    11. [MigrationLog](#migrationlog)
    12. [MigrationGenerator](#migrationgenerator)
    13. [Operation](#operation)
    14. [Translator](#translator)
3. [Code_Quality](#code_quality)

## Overview

The project involves managing database migrations, operations, and models through a set of interrelated classes. These classes provide a structured way to track schema changes, generate migrations, introspect the database for state changes, and operate on project configurations.

## Classes

### BaseModel

The `BaseModel` class serves as the parent class for all database models in the project. It registers all classes which are descendants of it for handling database operations and provides interface for simple user interaction.

Key responsibilities:
- Register models in global table.
- Manage relationships and field definitions on the models.

### Field

The `Field` class represents the columns or fields in database tables. Fields are used to define models properties.

Key responsibilities:
- Define field attributes.

### FieldInfo

`FieldInfo` holds metadata related to the fields in the project. This can include properties like constraints, default values, and additional flags related to how fields should be handled in migrations and database operations.

Key responsibilities:
- Store information related to field characteristics.
- Assist with schema validation and migration operations.

### Relationship

The `Relationship` class is responsible for defining the relationships between models in a database schema. It provides functionality for referencing other models directly from class.

Key responsibilities:
- Define relationships between tables/models.


### BaseManagerInterface

The `BaseManagerInterface` defines the foundational structure that any manager class in the system should implement and is responsible for establishing connection with correct database. It ensures a consistent API for all manager classes and enforces common functions for interacting with the project's data model and migrations.

Key responsibilities:
- Define mandatory manager methods
- Provide a structure for managing database interactions.

### Session

The `Session` class is responsible for managing the current database session. It acts as interface between database engine and user, provides transaction management, and ensures consistent data during operation execution.

Key responsibilities:
- Handle database session management.
- Manage transactions and queries during CRUD operations execution.

### MigrationManager

The `MigrationsManager` is the central component for managing migrations throughout the project. It interacts with the migration history and coordinates with the other classes involved in migration generation and execution.

Key responsibilities:
- Coordinate the migration process (upward, downward).
- Coordinate generating migration files

### SchemaIntrospector

The `SchemaIntrospector` is responsible for analyzing the structure of the current database schema and comparing it with the defined models in the project. It provides insight into the existing database schema to assist in detecting changes or required updates in models. It is used to create list of operations to apply new changes.

Key responsibilities:
- Examine the current database schema.
- Generate schema comparison reports to detect necessary updates.
- Examine order in which new schema changes should be applied using topological sort algorithm

### MigrationIntrospector

The `MigrationIntrospector` provides introspection capabilities to analyze migration files one by one to provide current database schema.

Key responsibilities:
- Examine the current migration schema and return ProjectState.


### ProjectState

`ProjectState` represents the current state of the project's migration schema. It is used for comparing new schema with already created migrations

Key responsibilities:
- Represent the configuration and current state of the schema in project.


### MigrationLog

The `MigrationLog` class tracks the history of executed migrations. It records which migrations have been applied to the database, including timestamps and statuses, ensuring that migrations are only applied once and that rollback operations are supported.

Key responsibilities:
- Maintain a history of migrations.


### MigrationGenerator

The `MigrationGenerator` is responsible for creating migration files that represent changes to the database schema. It uses list of Operation classes to create migration files.

Key responsibilities:
- Generate migration files based on model changes.

### Operation

The `Operation` class defines the possible operations for migrations, such as adding a table, altering fields. These operations represent the basic actions that can be included in a migration script and can be performed on the database.

Key responsibilities:
- Provide interface for common migration operations
- Contains data needed for Translator to create and apply database migration schema to database

### Translator

The `Translator` is responsible for converting the abstract migration operations into specific SQL statements for a given database system. It ensures that migration files are generated with correct SQL syntax for the target database.

Key responsibilities:
- Convert migration operations into SQL statements.
- Provide compatibility across different database systems (e.g., PostgreSQL, MySQL, SQLite).


## Code_Quality

### Test Coverage

The codebase demonstrates a strong overall test coverage of **93%**, indicating good attention to code quality and thorough testing practices.

### Inline Documentation

Additionally, we have implemented inline documentation (docstrings) for all classes to enhance code readability and maintainability.


## Conclusion

The classes in this project structure form the foundation for database migration management and operations. By separating concerns into different components such as model definitions, migration generation, introspection, and SQL translation, the project achieves modularity, reusability, and maintainability.