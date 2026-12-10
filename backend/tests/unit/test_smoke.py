"""Smoke tests that need no database connection.

These exist so `pytest` reports a result on a fresh clone. Everything under
tests/integration and the service tests need a running test database.
"""

from app import create_app
from app.config import Config


def test_config_exposes_api_prefix():
    assert Config.API_PREFIX == '/api/v1'


def test_database_type_is_a_supported_backend():
    assert Config.DATABASE_TYPE in ('mysql', 'postgres')


def test_app_factory_registers_api_blueprint():
    app = create_app()
    rules = [rule.rule for rule in app.url_map.iter_rules()]
    assert any(rule.startswith('/api/v1') for rule in rules)
