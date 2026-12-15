OWNER = "OWNER"
STAFF = "STAFF"
COACH = "COACH"
TRAINEE = "TRAINEE"

ROLE_DEFINITIONS = {
    OWNER: {
        "description": "Single gym owner who manages staff accounts, access hours, and administrative statistics.",
        "permissions": [
            "account.add_staff",
            "account.change_staff",
            "account.view_staff",
            "account.deactivate_staff",
            "account.activate_staff",
            "account.reset_staff_password",
            "schedules.manage_access_hours",
            "schedules.view_access_hours",
            "analytics.view_statistics",
        ],
    },
    STAFF: {
        "description": "Reception staff who manage trainees, coaches, subscriptions, assignments, measurements, and access hours.",
        "permissions": [
            "account.add_trainee",
            "account.change_trainee",
            "account.view_trainee",
            "account.deactivate_trainee",
            "account.activate_trainee",
            "account.reset_trainee_password",
            "account.add_coach",
            "account.change_coach",
            "account.view_coach",
            "account.deactivate_coach",
            "account.activate_coach",
            "account.reset_coach_password",
            "account.view_specialization",
            "subscriptions.manage_subscriptions",
            "subscriptions.assign_coach",
            "subscriptions.manage_measurements",
            "schedules.manage_access_hours",
            "schedules.view_access_hours",
        ],
    },
    COACH: {
        "description": "Coach who manages workout routines and tracks progress/measurements for assigned trainees only.",
        "permissions": [
            "account.view_assigned_trainee",
            "subscriptions.view_assigned_measurements",
            "workouts.manage_assigned_routine",
            "workouts.view_assigned_performance",
            "schedules.view_all_access_hours",
        ],
    },
    TRAINEE: {
        "description": "Trainee who views own data, subscription, assigned coach, routine, and logs own workout performance.",
        "permissions": [
            "account.view_own_profile",
            "subscriptions.view_own_subscription",
            "subscriptions.view_own_measurements",
            "workouts.view_own_routine",
            "workouts.log_own_performance",
            "schedules.view_gender_access_hours",
        ],
    },
}