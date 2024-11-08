from zprp_orm_group_1_2024z.adapters.base_adapter import BaseAdapter


class MigrationElement:

    adapter: BaseAdapter
    operations: list[ColumnOperation | TableOperation] = []

    def migrate(self, preview: bool = False):
        """
        This will execute the migration for all the migration elements
        """

        table = MigrationElement.__subclasses__()

        # WARNING: i dont know what is that xd
        # self.adapter = table[0].adapter

        for cls in table:
            table_instance = cls()
            table_instance.adapter.execute_migration(preview)
