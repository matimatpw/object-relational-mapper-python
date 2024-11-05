from zprp_orm_group_1_2024z.database.DatabaseConnection import Database

def main():
    database = Database("postgresql", "docker", "world", "http://localhost", "5432", "postgres")

if __name__ == "__main__":
    main()