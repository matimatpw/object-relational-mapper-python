

class ColumnSchema:
    column_name: str
    data_type: str
    nullable: bool

    def __init__(self, column_name: str, data_type: str, nullable: bool):
        self.column_name = column_name
        self.data_type = data_type
        self.nullable = nullable
