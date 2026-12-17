from rest_framework.exceptions import APIException


class HistoricalRoutineLocked(APIException):
    status_code = 409
    default_detail = "Can't update previous version"
    default_code = "historical_routine_locked"


class RoutineVersionConflict(APIException):
    status_code = 409
    default_detail = "The routine was updated by another process"
    default_code = "routine_version_conflict"
