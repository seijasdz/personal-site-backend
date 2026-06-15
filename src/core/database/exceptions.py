class DatabaseError(Exception):
    """Base exception for cross-cutting database concerns."""


class UnitOfWorkError(DatabaseError):
    """Raised when a unit of work is used outside its valid lifecycle."""
