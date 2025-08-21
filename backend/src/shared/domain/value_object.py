from abc import ABC, abstractmethod
from typing import Any, Dict, Tuple


class ValueObject(ABC):
    """Base class for immutable value objects in DDD.

    Value objects are immutable and compared by their attributes.
    """

    def __init__(self, **kwargs) -> None:
        """Initialize value object with attributes."""
        self._attributes = kwargs.copy()
        self._validate()
        # Make the object immutable after initialization
        object.__setattr__(self, '_initialized', True)

    def __setattr__(self, name: str, value: Any) -> None:
        """Prevent modification after initialization."""
        if hasattr(self, '_initialized') and self._initialized:
            raise AttributeError(f"Cannot modify immutable value object attribute '{name}'")
        super().__setattr__(name, value)

    @property
    def attributes(self) -> Dict[str, Any]:
        """Get a copy of the value object's attributes."""
        return self._attributes.copy()

    @abstractmethod
    def _validate(self) -> None:
        """Validate the value object's state.

        Raises:
            ValidationException: If validation fails
        """
        pass

    def _get_equality_components(self) -> Tuple[Any, ...]:
        """Get components for equality comparison."""
        return tuple(sorted(self._attributes.items()))

    def __eq__(self, other: object) -> bool:
        """Compare value objects by their attributes."""
        if not isinstance(other, ValueObject):
            return False
        return self._get_equality_components() == other._get_equality_components()

    def __hash__(self) -> int:
        """Make value object hashable based on its attributes."""
        return hash(self._get_equality_components())

    def __repr__(self) -> str:
        """String representation of the value object."""
        attrs = ", ".join(f"{k}={v!r}" for k, v in self._attributes.items())
        return f"{self.__class__.__name__}({attrs})"
