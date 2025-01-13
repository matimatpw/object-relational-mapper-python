### Project Design Proposal

# Harmonogram

| ID | Cel                                                  | Deadline planowany  | Deadline końcowy |
|----|------------------------------------------------------|---------------------|------------------|
| 01 | Utworzenie klasy BaseModel                           | 29.10.2024          | 29.10.2024       |
| 02 | Utworzenie klas modeli                               | 29.10.2024          | 29.10.2024       |
| 03 | Konfiguracja środowiska wirtualnego                  | 05.11.2024          | 05.11.2024       |
| 04 | Utworzenie silnika do połączenia z bazą danych       | 05.11.2024          | 05.11.2024       |
| 05 | Utworzenie sesji i transakcji                        | 05.11.2024          | 05.11.2024       |
| 06 | Implementacja "CRUD" (częściowa)                     | 12.11.2024          | 12.11.2024       |
| 07 | Implementacji walidacji danych                       | 12.11.2024          | 12.11.2024       |
| 08 | Gotowy prototyp                                      | 19.11.2024          | 19.11.2024       |
| 09 | Dalsza implementacja metod "CRUD"                    | 19.11.2024          | 15.12.2024       |
| 10 | Implementacja generowania plików migracyjnych        | 26.11.2024          | 02.01.2025       |
| 11 | Implementacja migracji                               | 26.11.2024          | 06.01.2025       |
| 12 | Stworzenie dokumentacji i instrukcji użytkownika     | 03.12.2024          | 09.01.2025       |
| 13 | Utworzenie i przeprowadzenie testów                  | 03.12.2024          | 11.01.2025       |
| 14 | Zakończenie projektu                                 | 10.12.2024          | 13.01.2025       |


# Bibliografia
1. https://docs.pydantic.dev/latest/concepts/models/#basic-model-usage -> przykład jak powinien działać model w ORM
2. https://docs.djangoproject.com/en/5.1/topics/migrations/ - przykład narzędzia do migracji
3. https://www.sqlalchemy.org/ -> przykład jak zbudować ORM
4. https://docs.python.org/3/library/venv.html -> jak utworzyć własne środowisko wirtualne Pythona
5. https://pdm-project.org/en/latest/ -> narzędzie budowania projektu


# Planowane eksperymenty/testy
1. Testy zgodności: eksperymenty z różnymi systemami baz danych (np. PostgreSQL, MySQL, SQLite) w celu sprawdzenia kompatybilności z różnymi systemami.
2. Eksperymenty z walidacją danych: sprawdzenie, jak ORM radzi sobie z błędnymi danymi oraz niepoprawnymi relacjami.
3. Testy wydajnościowe: porównanie wydajności nowego ORM z istniejącymi rozwiązaniami (Django ORM, SQLAlchemy, SQLModel, Tortoise).
4. Testy migracji: test generacji plików migracji i utworzenia tabel i wartości w bazie danych na podstawie tych plików.


# Funkcjonalności
1. Możliwość migracji danych.
2. Automatyczne generowanie plików migracji.
3. Dostosowywanie tabel w bazie do nowych wersji modeli.
4. Nie naruszanie istniejących danych.
5. Możliwość wykonywania operacji select, insert, update, delete na bazie danych.
6. Walidacja danych z encjami.



# Stack technologiczny
- Język programowania: Python
- System kontroli wersji: Git
- autoformatter: black
- środowiska wirtualne Pythona: venv
- Narzędzie budowania projektu: pdm
- testy: pytest
- oskryptowane budowanie i uruchamianie aplikacji: Make
