"""Verify the PostgreSQL test database before product tests start using it."""

import pytest
from django.contrib.contenttypes.models import ContentType
from django.db import connection


@pytest.mark.django_db
def test_orm_writes_use_a_separate_migrated_database():
    connection.ensure_connection()
    assert connection.connection.info.dbname == "test_event_booking"

    # This write must only reach the test database and is rolled back by pytest.
    record = ContentType.objects.create(app_label="database_isolation_probe", model="probe")

    assert ContentType.objects.filter(pk=record.pk).exists()
