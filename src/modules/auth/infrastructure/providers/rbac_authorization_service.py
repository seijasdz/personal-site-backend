from modules.auth.application.contracts.authorization_service import (
    AuthorizationService,
)
from modules.auth.application.dto.authorization_request import AuthorizationRequest
from modules.auth.application.dto.authorization_result import AuthorizationResult
from modules.auth.application.exceptions.authorization_errors import (
    InsufficientRoleError,
)


class RbacAuthorizationService(AuthorizationService):
    def evaluate(self, request: AuthorizationRequest) -> AuthorizationResult:
        authorized = request.subject_role == request.required_role
        return AuthorizationResult(
            authorized=authorized,
            subject_role=request.subject_role,
            required_role=request.required_role,
        )

    def enforce(self, request: AuthorizationRequest) -> None:
        result = self.evaluate(request)
        if result.authorized:
            return

        raise InsufficientRoleError(
            "Role "
            f"'{request.subject_role.value}' is insufficient for required role "
            f"'{request.required_role.value}'."
        )
