from core.exceptions import (
    BadRequestError,
    ConflictError,
    ForbiddenError,
    NotFoundError,
    UnauthorizedError,
)


class InvalidCredentialsError(UnauthorizedError):
    default_detail = "Invalid phone number or password."
    default_code = "invalid_credentials"


class AccountTemporarilyLockedError(UnauthorizedError):
    default_detail = "Account is temporarily locked due to failed login attempts."
    default_code = "account_temporarily_locked"


class PasswordChangeRequiredError(ForbiddenError):
    default_detail = "Password change is required before continuing."
    default_code = "password_change_required"


class InvalidOrRevokedTokenError(UnauthorizedError):
    default_detail = "Token is invalid, expired, or has been revoked."
    default_code = "invalid_or_revoked_token"


class AccountNotFoundError(NotFoundError):
    default_detail = "Account was not found."
    default_code = "account_not_found"


class PhoneAlreadyExistsError(ConflictError):
    default_detail = "An account with this phone number already exists."
    default_code = "phone_already_exists"


class SingleOwnerViolationError(ConflictError):
    default_detail = "Only one OWNER account is allowed."
    default_code = "single_owner_violation"


class AccountStatusConflictError(ConflictError):
    default_detail = "Account status cannot be changed to the requested state."
    default_code = "account_status_conflict"


class CoachHasAssignedTraineesError(ConflictError):
    default_detail = "Cannot deactivate a coach with assigned trainees."
    default_code = "coach_has_assigned_trainees"


class GenderAssignmentConflictError(ConflictError):
    default_detail = "Gender change conflicts with current assignments."
    default_code = "gender_assignment_conflict"


class InvalidAccountDataError(BadRequestError):
    default_detail = "Invalid account or specialization data."
    default_code = "invalid_account_data"