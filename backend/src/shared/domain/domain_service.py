"""Domain service abstractions for DDD."""

from abc import ABC, abstractmethod
from typing import Any


class DomainService(ABC):
    """Base class for domain services.

    Domain services encapsulate domain logic that doesn't naturally
    fit within an entity or value object. They represent operations
    or workflows that involve multiple aggregates or external systems.
    """

    @abstractmethod
    async def execute(self, *args: Any, **kwargs: Any) -> Any:
        """Execute the domain service operation.

        Args:
            *args: Service-specific arguments
            **kwargs: Service-specific keyword arguments

        Returns:
            Service-specific result
        """
        pass


class IDomainPolicy(ABC):
    """Interface for domain policies.

    Policies encapsulate business rules that involve multiple
    aggregates or complex decision logic.
    """

    @abstractmethod
    def is_satisfied(self, *args: Any, **kwargs: Any) -> bool:
        """Check if the policy is satisfied.

        Args:
            *args: Policy-specific arguments
            **kwargs: Policy-specific keyword arguments

        Returns:
            True if policy is satisfied
        """
        pass

    @abstractmethod
    def get_violation_reason(self) -> str:
        """Get the reason why the policy was violated.

        Returns:
            Human-readable violation reason
        """
        pass


class IFactory(ABC):
    """Interface for aggregate factories.

    Factories encapsulate complex aggregate creation logic,
    especially when creation involves multiple steps or validations.
    """

    @abstractmethod
    async def create(self, *args: Any, **kwargs: Any) -> Any:
        """Create an aggregate or entity.

        Args:
            *args: Factory-specific arguments
            **kwargs: Factory-specific keyword arguments

        Returns:
            The created aggregate or entity
        """
        pass
