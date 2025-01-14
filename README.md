# ZPRP - Implementacja nowego ORMa dla języka Python

Projekt zawiera ORM umożliwiający intuicyjną obsługę operacji CRUD oraz zarządzanie migracjami w bazach danych takich jak **MySQL**, **SQLite** oraz **PostgreSQL**. Projekt został stworzony z myślą o prostocie i elastyczności, zachowując przy tym możliwość obsługi zaawansowanych scenariuszy.

## Kluczowe funkcjonalności

### Operacje CRUD
ZPRP umożliwia wykonywanie podstawowych operacji na danych:
- **Create**: Tworzenie nowych rekordów
- **Select**: Pobieranie rekordów
- **Update**: Aktualizacja istniejących rekordów
- **Delete**: Usuwanie rekordów

### Zarządzanie migracjami
ZPRP obsługuje pełny cykl życia migracji:
- **Generowanie migracji**: Automatyczne tworzenie plików migracyjnych na podstawie zmian w modelach z pełną niezależnością od konkretnej bazy danych
- **Aplikowanie migracji**: Wykonanie migracji, by zaktualizować strukturę podpiętej bazy danych
- **Rollback migracji**: Wycofanie migracji do wcześniejszego stanu

### Obsługiwane bazy danych
- MySQL
- SQLite
- PostgreSQL

## Technologie używane w projekcie
- **black**: Formatter kodu dla zachowania spójności stylu
- **pdm**: Menedżer pakietów dla Pythona
- **venv**: Izolowane środowisko wirtualne
- **make**: Automatyzacja poleceń
- **pytest**: Framework do testowania jednostkowego
- **docker**: Konteneryzator służący do utworzenia bazy danych
PostgreSQL i MySQL
- **tox**: Testowanie projektu dla różnych wersji języka Python

## Instalacja

### Wymagania wstępne

Przed uruchomieniem projektu upewnij się, że masz zainstalowane:
- Python 3.10+
- make
- pdm
- venv

### Krok 1: Klonowanie repozytorium

```bash
git clone https://gitlab-stud.elka.pw.edu.pl/kmultan/zprp-orm-group-1-2024z.git
cd zprp-orm-group-1-2024z
```

### Krok 2: Tworzenie środowiska wirtualnego

```bash
python -m venv venv
source venv/bin/activate
```

### Krok 3: Instalacja zależności

```bash
pdm install
```

## Główne klasy i funkcje

### create_engine
Funkcja tworząca silnik połączenia z bazą danych obsługującą MySQL, SQLite lub PostgreSQL.

### MigrationManager
Zarządza procesem migracji, w tym generowaniem, aplikowaniem i wycofywaniem zmian w bazach danych.

### Session
Klasa zarządzająca sesją, pozwalająca na wykonywanie operacji CRUD i zarządzanie transakcjami.

### Field
Reprezentuje pole w modelu bazy danych, umożliwia definiowanie jego typu oraz ograniczeń (np. unikalności).

### Relationship
Umożliwia definiowanie relacji pomiędzy modelami i dostęp do danych połączonego modelu bez wykonywania oddzielnego zapytania.


## Użycie

### Uruchamianie migracji

Projekt umożliwia wykonywanie wszystkich operacji przy pomocy polecenia `make`. Specyfikacja operacji odbywa się za pomocą parametru `op`.

#### Składnia:

```bash
make orm op={operation} database={database} migration_number={migration_to_rollback_number}
```

#### Argumenty:
#### Wymagane:
- op - typ operacji do wykonania
#### Opcjonalne:
- database - typ bazy danych (postgres, mysql, sqlite), domyślnie postgres
- migration_number - numer sekwencyjny migracji do której ma zajść rollback, domyślnie 0 (wszystkie migracje wycofane)


#### Dostępne operacje:

| **Operacja**            | **Opis**                        |
|-------------------------|----------------------------------|
| `generate`   | Generowanie pliku migracyjnego  |
| `apply`     | Aplikowanie wszystkich migracji |
| `rollback`  | Wycofanie ostatniej migracji    |

#### Przykłady:

- Generowanie migracji:

  ```bash
  make orm op=generate
  ```

- Wycofywanie migracji:

  ```bash
  make orm op=rollback database=mysql migration_number=2
  ```

## Testy
Przed uruchomieniem testów aktywuj potrzebne bazy danych, wykonując polecenie:
```bash
make db_d
```

Aby uruchomić wszystkie testy jednostkowe, wykonaj następujące polecenie:

```bash
make test
```

Aby uruchomić wszystkie testy na kilku wersjach pythona, wykonaj następujące polecenie:

```bash
tox
```


## Potencjalne kierunki rozwoju
- Rozwinięcie biblioteki o bardziej skomplikowane struktury bazy danych np. indeksy, funkcje, kursory
- Dodanie większej ilości parametrów do klasy Field i ich obsługa np. onupdate
- Dodanie obsługi kolejnych relacyjnych baz danych np. Oracle Database
- Dependencies dodane do migracji, czyli zależności jakie migracje muszą powstać


---
**Autorzy:**
- Kacper Multan
- Mateusz Matukiewicz
- Dawid Budzyński

**Licencja:** MIT
