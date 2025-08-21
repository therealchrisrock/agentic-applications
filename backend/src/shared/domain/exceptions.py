class DomainException(Exception):
    pass


class ValidationException(DomainException):
    pass


class BusinessRuleException(DomainException):
    pass


class EntityNotFoundException(DomainException):
    pass


class ConcurrencyException(DomainException):
    pass


class InvariantViolationException(DomainException):
    pass
