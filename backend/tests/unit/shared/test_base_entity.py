import pytest
from datetime import datetime
from uuid import UUID, uuid4

from src.shared.domain.base_entity import BaseEntity


class __TestEntity(BaseEntity):
    """Test implementation of BaseEntity."""

    def __init__(self, entity_id=None, name="test"):
        super().__init__(entity_id)
        self.name = name


class TestBaseEntity:
    """Test cases for BaseEntity."""

    def test_entity_creation_with_id(self):
        """Test entity creation with provided ID."""
        entity_id = uuid4()
        entity = _TestEntity(entity_id)

        assert entity.id == entity_id
        assert isinstance(entity.created_at, datetime)
        assert isinstance(entity.updated_at, datetime)
        assert entity.created_at == entity.updated_at

    def test_entity_creation_without_id(self):
        """Test entity creation without provided ID generates UUID."""
        entity = _TestEntity()

        assert isinstance(entity.id, UUID)
        assert isinstance(entity.created_at, datetime)
        assert isinstance(entity.updated_at, datetime)

    def test_entity_equality(self):
        """Test entity equality is based on ID."""
        entity_id = uuid4()
        entity1 = _TestEntity(entity_id, "first")
        entity2 = _TestEntity(entity_id, "second")
        entity3 = _TestEntity(uuid4(), "third")

        assert entity1 == entity2  # Same ID, different data
        assert entity1 != entity3  # Different IDs
        assert entity1 != "not an entity"  # Different type

    def test_entity_hash(self):
        """Test entity can be used in sets and as dict keys."""
        entity1 = _TestEntity()
        entity2 = _TestEntity()

        entity_set = {entity1, entity2}
        assert len(entity_set) == 2

        entity_dict = {entity1: "first", entity2: "second"}
        assert len(entity_dict) == 2

    def test_update_timestamp(self):
        """Test timestamp update functionality."""
        entity = _TestEntity()
        original_created = entity.created_at
        original_updated = entity.updated_at

        # Small delay to ensure timestamp changes
        import time

        time.sleep(0.001)

        entity.update_timestamp()

        assert entity.created_at == original_created  # Should not change
        assert entity.updated_at > original_updated  # Should be updated

    def test_to_dict(self):
        """Test entity serialization to dictionary."""
        entity = _TestEntity()
        entity_dict = entity.to_dict()

        assert "id" in entity_dict
        assert "created_at" in entity_dict
        assert "updated_at" in entity_dict
        assert entity_dict["id"] == str(entity.id)
        assert entity_dict["created_at"] == entity.created_at.isoformat()
        assert entity_dict["updated_at"] == entity.updated_at.isoformat()
