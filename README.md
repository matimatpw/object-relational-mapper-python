# ZPRP - Implementacja nowego ORMa dla języka Python


Projekt polega na stworzeniu nowego narzędzia, które mogłoby być konkurencją dla takich bibliotek, jak wbudowany ORM Django, SQLAlchemy, SQLModel (oparty na SQLAlchemy), czy Tortoise. Definicja modeli powinna być o bibliotekę Pydantic (wykorzystywaną m. in. przez FastAPI i co za tym idzie SQLModel).

Projekt powinien zawierać narzędzie do migracji baz danych.
Takie narzędzie powinno automatycznie generować pliki migracji w języku Python, na podstawie których będzie można później wygenerować polecenia SQL modyfikujące tabele w bazie tak, aby je dostosować do nowych wersji modeli, nie naruszając jednocześnie istniejących danych.
Bardzo zalecana jest inspiracja ORM Django - https://docs.djangoproject.com/en/5.1/topics/migrations/.
Warto zapoznać się też z innymi narzędziami, takimi jak alembic.

