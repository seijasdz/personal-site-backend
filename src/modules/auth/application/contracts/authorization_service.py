from abc import ABC, abstractmethod

from modules.auth.application.dto.authorization_request import AuthorizationRequest
from modules.auth.application.dto.authorization_result import AuthorizationResult


class AuthorizationService(ABC):
    @abstractmethod
    def evaluate(self, request: AuthorizationRequest) -> AuthorizationResult: ...

    @abstractmethod
    def enforce(self, request: AuthorizationRequest) -> None: ...
