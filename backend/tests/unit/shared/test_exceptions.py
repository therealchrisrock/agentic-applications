import pytest

from src.shared.domain.exceptions import (
    DomainException,
    ValidationException,
    BusinessRuleException,
    EntityNotFoundException,
    ConcurrencyException,
    InvariantViolationException,
)


class TestDomainExceptions:
    """Test cases for domain exceptions."""

    def test_domain_exception_is_base_exception(self):
        """Test that DomainException is the base for all domain exceptions."""
        exception = DomainException("Base domain error")

        assert isinstance(exception, Exception)
        assert str(exception) == "Base domain error"

    def test_validation_exception_inheritance(self):
        """Test ValidationException inherits from DomainException."""
        exception = ValidationException("Invalid input")

        assert isinstance(exception, DomainException)
        assert isinstance(exception, Exception)
        assert str(exception) == "Invalid input"

    def test_business_rule_exception_inheritance(self):
        """Test BusinessRuleException inherits from DomainException."""
        exception = BusinessRuleException("Business rule violated")

        assert isinstance(exception, DomainException)
        assert isinstance(exception, Exception)
        assert str(exception) == "Business rule violated"

    def test_entity_not_found_exception_inheritance(self):
        """Test EntityNotFoundException inherits from DomainException."""
        exception = EntityNotFoundException("Entity not found")

        assert isinstance(exception, DomainException)
        assert isinstance(exception, Exception)
        assert str(exception) == "Entity not found"

    def test_concurrency_exception_inheritance(self):
        """Test ConcurrencyException inherits from DomainException."""
        exception = ConcurrencyException("Concurrency conflict")

        assert isinstance(exception, DomainException)
        assert isinstance(exception, Exception)
        assert str(exception) == "Concurrency conflict"

    def test_invariant_violation_exception_inheritance(self):
        """Test InvariantViolationException inherits from DomainException."""
        exception = InvariantViolationException("Invariant violated")

        assert isinstance(exception, DomainException)
        assert isinstance(exception, Exception)
        assert str(exception) == "Invariant violated"

    def test_exceptions_can_be_raised_and_caught(self):
        """Test that exceptions can be properly raised and caught."""
        # Test ValidationException
        with pytest.raises(ValidationException) as exc_info:
            raise ValidationException("Validation failed")
        assert str(exc_info.value) == "Validation failed"

        # Test BusinessRuleException
        with pytest.raises(BusinessRuleException) as exc_info:
            raise BusinessRuleException("Rule broken")
        assert str(exc_info.value) == "Rule broken"

        # Test EntityNotFoundException
        with pytest.raises(EntityNotFoundException) as exc_info:
            raise EntityNotFoundException("User not found")
        assert str(exc_info.value) == "User not found"

        # Test ConcurrencyException
        with pytest.raises(ConcurrencyException) as exc_info:
            raise ConcurrencyException("Version conflict")
        assert str(exc_info.value) == "Version conflict"

        # Test InvariantViolationException
        with pytest.raises(InvariantViolationException) as exc_info:
            raise InvariantViolationException("Invariant broken")
        assert str(exc_info.value) == "Invariant broken"

    def test_exceptions_can_be_caught_as_domain_exception(self):
        """Test that all domain exceptions can be caught as DomainException."""
        exceptions_to_test = [
            ValidationException("validation error"),
            BusinessRuleException("business rule error"),
            EntityNotFoundException("entity not found error"),
            ConcurrencyException("concurrency error"),
            InvariantViolationException("invariant error"),
        ]

        for exception in exceptions_to_test:
            with pytest.raises(DomainException):
                raise exception

    def test_exceptions_with_no_message(self):
        """Test exceptions can be created without messages."""
        exceptions = [
            DomainException(),
            ValidationException(),
            BusinessRuleException(),
            EntityNotFoundException(),
            ConcurrencyException(),
            InvariantViolationException(),
        ]

        for exception in exceptions:
            assert isinstance(exception, Exception)
            # Should be able to convert to string without error
            str(exception)

    def test_exceptions_with_complex_messages(self):
        """Test exceptions with complex error messages."""
        complex_message = {
            "field": "email",
            "error": "Invalid format",
            "value": "not-an-email",
            "code": "VALIDATION_ERROR",
        }

        exception = ValidationException(str(complex_message))
        assert str(complex_message) in str(exception)

    def test_exception_chaining(self):
        """Test exception chaining works properly."""
        original_error = ValueError("Original error")

        try:
            raise original_error
        except ValueError as e:
            try:
                raise DomainException("Domain error occurred") from e
            except DomainException as domain_error:
                assert domain_error.__cause__ is original_error
                assert isinstance(domain_error, DomainException)
