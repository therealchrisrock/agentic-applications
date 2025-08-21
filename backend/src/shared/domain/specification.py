"""Specification pattern implementation for complex domain queries."""

from abc import ABC, abstractmethod
from typing import Any, Generic, TypeVar

T = TypeVar("T")


class Specification(ABC, Generic[T]):
    """Base specification for expressing domain rules and queries.

    The specification pattern allows complex business rules to be
    expressed as reusable, composable objects.
    """

    @abstractmethod
    def is_satisfied_by(self, candidate: T) -> bool:
        """Check if the candidate satisfies the specification.

        Args:
            candidate: The object to test

        Returns:
            True if specification is satisfied
        """
        pass

    def and_(self, other: "Specification[T]") -> "AndSpecification[T]":
        """Combine with another specification using AND logic."""
        return AndSpecification(self, other)

    def or_(self, other: "Specification[T]") -> "OrSpecification[T]":
        """Combine with another specification using OR logic."""
        return OrSpecification(self, other)

    def not_(self) -> "NotSpecification[T]":
        """Negate this specification."""
        return NotSpecification(self)

    @abstractmethod
    def to_sql_clause(self) -> Any:
        """Convert specification to SQL clause for repository queries.

        Returns:
            SQLAlchemy filter clause
        """
        pass


class AndSpecification(Specification[T]):
    """Specification that combines two specifications with AND logic."""

    def __init__(self, left: Specification[T], right: Specification[T]) -> None:
        self._left = left
        self._right = right

    def is_satisfied_by(self, candidate: T) -> bool:
        return self._left.is_satisfied_by(candidate) and self._right.is_satisfied_by(
            candidate
        )

    def to_sql_clause(self) -> Any:
        from sqlalchemy import and_

        return and_(self._left.to_sql_clause(), self._right.to_sql_clause())


class OrSpecification(Specification[T]):
    """Specification that combines two specifications with OR logic."""

    def __init__(self, left: Specification[T], right: Specification[T]) -> None:
        self._left = left
        self._right = right

    def is_satisfied_by(self, candidate: T) -> bool:
        return self._left.is_satisfied_by(candidate) or self._right.is_satisfied_by(
            candidate
        )

    def to_sql_clause(self) -> Any:
        from sqlalchemy import or_

        return or_(self._left.to_sql_clause(), self._right.to_sql_clause())


class NotSpecification(Specification[T]):
    """Specification that negates another specification."""

    def __init__(self, specification: Specification[T]) -> None:
        self._specification = specification

    def is_satisfied_by(self, candidate: T) -> bool:
        return not self._specification.is_satisfied_by(candidate)

    def to_sql_clause(self) -> Any:
        from sqlalchemy import not_

        return not_(self._specification.to_sql_clause())


class AlwaysTrueSpecification(Specification[T]):
    """Specification that is always satisfied."""

    def is_satisfied_by(self, candidate: T) -> bool:
        return True

    def to_sql_clause(self) -> Any:
        from sqlalchemy import true

        return true()


class AlwaysFalseSpecification(Specification[T]):
    """Specification that is never satisfied."""

    def is_satisfied_by(self, candidate: T) -> bool:
        return False

    def to_sql_clause(self) -> Any:
        from sqlalchemy import false

        return false()
