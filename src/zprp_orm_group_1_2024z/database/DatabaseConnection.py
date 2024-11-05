from typing import List, Union, Optional, Type
from pydantic import BaseModel, Field, ValidationError
import mysql.connector
import psycopg2

# Define Pydantic models for your data
class User(BaseModel):
    id: Optional[int] = Field(None, alias='id')
    name: str
    email: str

class Database:
    def __init__(self, db_type: str, username: str, password: str, host: str, port: str, database: str):
        """
        Initializes the database connection.

        Parameters:
        db_type (str): 'mysql' or 'postgresql'
        username (str): Database username
        password (str): Database password
        host (str): Database host (e.g., 'localhost')
        port (str): Database port (e.g., '5432' for PostgreSQL, '3306' for MySQL)
        database (str): Database name
        """
        self.db_type = db_type
        self.connection = None
        try:
            if db_type == 'mysql':
                self.connection = mysql.connector.connect(
                    user=username,
                    password=password,
                    host=host,
                    port=port,
                    database=database
                )
            elif db_type == 'postgresql':
                self.connection = psycopg2.connect(
                    user=username,
                    password=password,
                    host=host,
                    port=port,
                    dbname=database
                )
            else:
                raise ValueError("Invalid database type. Use 'mysql' or 'postgresql'.")
            print(f"Connected to {db_type} database: {database}")
        except Exception as e:
            print("Error connecting to database:", e)

    def execute_query(self, query: str, params: Optional[tuple] = None):
        """Execute a query with optional parameters."""
        with self.connection.cursor() as cursor:
            cursor.execute(query, params or ())
            self.connection.commit()
            return cursor

    def create_table(self):
        """Create a table for the User model."""
        create_table_sql = """
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            name VARCHAR(50) NOT NULL,
            email VARCHAR(50) NOT NULL UNIQUE
        );
        """
        try:
            self.execute_query(create_table_sql)
            print("Table 'users' created successfully.")
        except Exception as e:
            print("Error creating table:", e)

    def add_record(self, model: Type[BaseModel]):
        """Add a new record to the database."""
        try:
            user_data = model.dict(exclude={'id'})
            insert_sql = "INSERT INTO users (name, email) VALUES (%s, %s) RETURNING id;"
            cursor = self.execute_query(insert_sql, (user_data['name'], user_data['email']))
            model.id = cursor.fetchone()[0]  # Retrieve the ID of the new record
            print(f"Record added successfully with ID: {model.id}")
        except Exception as e:
            print("Error adding record:", e)

    def get_records(self, model: Type[BaseModel]) -> List[BaseModel]:
        """Retrieve all records from the table."""
        select_sql = "SELECT id, name, email FROM users;"
        try:
            cursor = self.execute_query(select_sql)
            records = cursor.fetchall()
            return [model(id=id, name=name, email=email) for id, name, email in records]
        except Exception as e:
            print("Error retrieving records:", e)
            return []

    def update_record(self, model: Type[BaseModel], record_id: int, updates: dict):
        """Update an existing record."""
        update_sql = "UPDATE users SET name = %s, email = %s WHERE id = %s;"
        try:
            self.execute_query(update_sql, (updates.get('name'), updates.get('email'), record_id))
            print(f"Record with ID {record_id} updated successfully.")
        except Exception as e:
            print("Error updating record:", e)

    def delete_record(self, record_id: int):
        """Delete a record from the table."""
        delete_sql = "DELETE FROM users WHERE id = %s;"
        try:
            self.execute_query(delete_sql, (record_id,))
            print(f"Record with ID {record_id} deleted successfully.")
        except Exception as e:
            print("Error deleting record:", e)

    def close(self):
        """Close the database connection."""
        if self.connection:
            self.connection.close()
            print("Database connection closed.")

# Usage example
if __name__ == "__main__":
    db = Database(db_type='postgresql', username='your_username', password='your_password',
                  host='localhost', port='5432', database='your_database')

    # Create table if not exists
    db.create_table()

    # Add a new user
    try:
        new_user = User(name="John Doe", email="john.doe@example.com")
        db.add_record(new_user)
    except ValidationError as e:
        print("Validation Error:", e)

    # Retrieve all users
    users = db.get_records(User)
    for user in users:
        print(user)

    # Update a user
    db.update_record(User, record_id=1, updates={"name": "Jane Doe", "email": "jane.doe@example.com"})

    # Delete a user
    db.delete_record(record_id=1)

    # Close the connection
    db.close()