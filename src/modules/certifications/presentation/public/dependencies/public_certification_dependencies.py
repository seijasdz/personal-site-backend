from infra.bootstrap.certifications import build_list_public_certifications_use_case
from modules.certifications.application.use_cases.public_certification_use_cases import (
    ListPublicCertificationsUseCase,
)


def get_list_public_certifications_use_case() -> ListPublicCertificationsUseCase:
    return build_list_public_certifications_use_case()
