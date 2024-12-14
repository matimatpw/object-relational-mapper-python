class BaseMigration:
    def up(self, engine):
        """Code to apply migration."""
        raise NotImplementedError("Up method must be implemented.")

    def down(self, engine):
        """Code to reverse migration."""
        raise NotImplementedError("Down method must be implemented.")