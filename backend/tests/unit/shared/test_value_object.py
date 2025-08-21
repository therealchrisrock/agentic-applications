import pytest

from src.shared.domain.value_object import ValueObject


class __TestValueObject(ValueObject):
    """Test implementation of ValueObject."""

    def __init__(self, name: str, value: int):
        super().__init__(name=name, value=value)

    def _validate(self):
        """Custom validation for test value object."""
        if self._attributes["value"] < 0:
            raise ValueError("Value must be non-negative")
        if not self._attributes["name"]:
            raise ValueError("Name cannot be empty")


class __SimpleValueObject(ValueObject):
    """Simple value object without validation."""

    def __init__(self, data: str):
        super().__init__(data=data)

    def _validate(self):
        """Simple validation that does nothing."""
        pass


class _TestValueObjectBehavior:
    """Test cases for ValueObject behavior."""

    def test_value_object_creation(self):
        """Test value object creation with attributes."""
        vo = _TestValueObject("test", 42)

        attributes = vo.attributes
        assert attributes["name"] == "test"
        assert attributes["value"] == 42

    def test_value_object_validation(self):
        """Test value object validation during creation."""
        # Valid creation
        vo = _TestValueObject("test", 42)
        assert vo.attributes["value"] == 42

        # Invalid value
        with pytest.raises(ValueError, match="Value must be non-negative"):
            _TestValueObject("test", -1)

        # Invalid name
        with pytest.raises(ValueError, match="Name cannot be empty"):
            _TestValueObject("", 42)

    def test_value_object_equality(self):
        """Test value object equality based on attributes."""
        vo1 = _TestValueObject("test", 42)
        vo2 = _TestValueObject("test", 42)
        vo3 = _TestValueObject("test", 43)
        vo4 = _TestValueObject("other", 42)
        simple_vo = _SimpleValueObject("test")

        assert vo1 == vo2  # Same attributes
        assert vo1 != vo3  # Different value
        assert vo1 != vo4  # Different name
        assert vo1 != simple_vo  # Different class
        assert vo1 != "not a value object"  # Different type

    def test_value_object_hash(self):
        """Test value object can be used in sets and as dict keys."""
        vo1 = _TestValueObject("test", 42)
        vo2 = _TestValueObject("test", 42)
        vo3 = _TestValueObject("test", 43)

        # Same attributes should have same hash
        assert hash(vo1) == hash(vo2)

        # Can be used in sets
        vo_set = {vo1, vo2, vo3}
        assert len(vo_set) == 2  # vo1 and vo2 are equal

        # Can be used as dict keys
        vo_dict = {vo1: "first", vo3: "second"}
        assert len(vo_dict) == 2
        assert vo_dict[vo2] == "first"  # vo2 equals vo1

    def test_attributes_property_returns_copy(self):
        """Test that attributes property returns a copy."""
        vo = _TestValueObject("test", 42)
        attributes = vo.attributes

        # Modifying the copy should not affect the original
        attributes["name"] = "modified"
        assert vo.attributes["name"] == "test"

    def test_value_object_immutability(self):
        """Test that value objects are effectively immutable."""
        vo = _TestValueObject("test", 42)

        # Should not be able to modify attributes directly
        with pytest.raises(AttributeError):
            vo._attributes = {"name": "hacked", "value": 999}

    def test_value_object_repr(self):
        """Test string representation of value object."""
        vo = _TestValueObject("test", 42)
        repr_str = repr(vo)

        assert "_TestValueObject" in repr_str
        assert "name='test'" in repr_str
        assert "value=42" in repr_str

    def test_empty_attributes(self):
        """Test value object with no attributes."""

        class EmptyValueObject(ValueObject):
            def __init__(self):
                super().__init__()

            def _validate(self):
                pass

        vo = EmptyValueObject()
        assert vo.attributes == {}
        assert repr(vo) == "EmptyValueObject()"

    def test_complex_attributes(self):
        """Test value object with complex attribute types."""

        class ComplexValueObject(ValueObject):
            def __init__(self, items: list, metadata: dict):
                super().__init__(items=items, metadata=metadata)

            def _validate(self):
                pass

        items = [1, 2, 3]
        metadata = {"type": "test", "version": 1}
        vo1 = ComplexValueObject(items, metadata)
        vo2 = ComplexValueObject([1, 2, 3], {"type": "test", "version": 1})

        assert vo1 == vo2
        assert vo1.attributes["items"] == items
        assert vo1.attributes["metadata"] == metadata
