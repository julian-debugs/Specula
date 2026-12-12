from alembic import command


def test_models_match_migrations(alembic_config):
    # Raises if the models contain changes that no migration covers
    command.check(alembic_config)
