
from apps.core.exceptions import ApplicationError, NotFoundError, BadRequestError, ForbiddenError
class AccountNotFoundError(NotFoundError):
    """
    Exception raised when an account is not found.
    """
    default_detail = "Account not found."
    default_code = "account_not_found"
class InvalidRoleError(BadRequestError):
    """
    Exception raised when an invalid role is provided.
    """
    default_detail = "Invalid role provided."
    default_code = "invalid_role"
class InvalidSpecializationError(BadRequestError):
    """
    Exception raised when an invalid specialization is provided.
    """
    default_detail = "Invalid specialization provided."
    default_code = "invalid_specialization"
class PhoneAlreadyExistsError(BadRequestError):
    """
    Exception raised when a phone number already exists.
    """
    default_detail = "Phone number already exists."
    default_code = "phone_already_exists"
class CoachHasAssignedTraineesError(BadRequestError):
    """
    Exception raised when a coach has assigned trainees.
    """
    default_detail = "Coach has assigned trainees."
    default_code = "coach_has_assigned_trainees"
class AccountAlreadyActiveError(BadRequestError):
    """
    Exception raised when an account is already active.
    """
    default_detail = "Account is already active."
    default_code = "account_already_active"
class GenderMismatchError(BadRequestError):
    """
    Exception raised when there is a gender mismatch.
    """
    default_detail = "Gender mismatch."
    default_code = "gender_mismatch"
class WrongPasswordError(BadRequestError):
    """
    Exception raised when the provided password is incorrect.
    """
    default_detail = "The provided password is incorrect."
    default_code = "wrong_password"