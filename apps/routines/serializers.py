from rest_framework import serializers

from apps.routines.models import WorkoutRoutine, Exercise, WorkoutDay


class ExerciseCreateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=100)
    sets = serializers.IntegerField()
    reps = serializers.IntegerField()
    target_weight = serializers.DecimalField(
        max_digits=6, decimal_places=2, min_value=0.50)
    rest_seconds = serializers.IntegerField(min_value=1)
    notes = serializers.CharField(
        max_length=300, required=False, allow_blank=True, allow_null=True
    )
    order = serializers.IntegerField(min_value=1)


class ExerciseOutputSerializer(serializers.ModelSerializer):
    class Meta:
        model = Exercise
        fields = [
            "id",
            "name",
            "sets",
            "reps",
            "target_weight",
            "rest_seconds",
            "notes",
            "order",
        ]


class WorkoutDayOutputSerializer(serializers.ModelSerializer):
    exercises = ExerciseOutputSerializer(many=True, read_only=True)

    class Meta:
        model = WorkoutDay
        fields = [
            "id",
            "name",
            "order",
            "exercises",
        ]


class CoachOutputSerializer(serializers.Serializer):
    id = serializers.IntegerField(source="pk")
    full_name = serializers.CharField(source="user.get_full_name")


class CurrentRoutineOutputSerializer(serializers.ModelSerializer):
    coach = CoachOutputSerializer(read_only=True)
    days = WorkoutDayOutputSerializer(many=True, read_only=True)

    class Meta:
        model = WorkoutRoutine
        fields = [
            "id",
            "name",
            "version",
            "is_current",
            "weekly_rest_days",
            "coach",
            "days",
        ]


class WorkoutDayCreateSerializer(serializers.Serializer):
    name = serializers.CharField(
        max_length=100, required=False, allow_blank=True)
    order = serializers.IntegerField(min_value=1)
    exercises = ExerciseCreateSerializer(many=True, allow_empty=False)

    def validate_exercise(self, value):
        orders = [exercise["order"] for exercise in value]

        if len(orders) != len(set(orders)):
            raise serializers.ValidationError(
                "Exercise's order must be unique per workout day")

        return value


class WorkoutRoutineCreateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=100)
    description = serializers.CharField(
        max_length=300, required=False, allow_blank=True)
    weekly_rest_days = serializers.IntegerField(min_value=0, max_value=6)
    days = WorkoutDayCreateSerializer(many=True, allow_empty=False)

    def validate_days(self, value):
        orders = [day["order"] for day in value]
        if len(orders) != len(set(orders)):
            raise serializers.ValidationError(
                "workout days's order must be unique per workout routine")

        return value


class WorkoutRoutineOutputSerializer(serializers.ModelSerializer):
    trainee_id = serializers.IntegerField(read_only=True)
    coach_id = serializers.IntegerField(read_only=True)
    days_count = serializers.SerializerMethodField()
    exercises_count = serializers.SerializerMethodField()

    class Meta:
        model = WorkoutRoutine
        fields = [
            "id",
            "trainee_id",
            "coach_id",
            "name",
            "version",
            "weekly_rest_days",
            "is_current",
            "days_count",
            "exercises_count",
        ]

    def get_days_count(self, obj):
        return obj.days.count()

    def get_exercises_count(self, obj):
        return sum(day.exercise.count() for day in obj.days.all())


class WorkoutRoutineUpdateSerializer(serializers.Serializer):
    name = serializers.CharField(
        max_length=100,
        required=False,
    )

    description = serializers.CharField(
        max_length=300,
        required=False,
        allow_blank=True,
    )

    weekly_rest_days = serializers.IntegerField(
        min_value=0,
        max_value=6,
        required=False,
    )

    days = WorkoutDayCreateSerializer(
        many=True,
        required=False,
        allow_empty=False,
    )

    def validate_days(self, value):
        orders = [day["order"] for day in value]

        if len(orders) != len(set(orders)):
            raise serializers.ValidationError(
                "Workout day orders must be unique."
            )

        return value


class HistoricalWorkoutRoutineSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkoutRoutine
        fields = [
            "id",
            "name",
            "version",
            "is_current",
            "created_at"
        ]


class RoutineHistorySerializer(serializers.Serializer):
    count = serializers.SerializerMethodField()
    results = HistoricalWorkoutRoutineSerializer(many=True, read_only=True)

    def get_count(self, obj):
        return obj["results"].count()


class WorkoutRoutineDetailSerializer(serializers.ModelSerializer):
    coach = serializers.SerializerMethodField()
    days = WorkoutDayOutputSerializer(many=True, read_only=True)

    class Meta:
        model = WorkoutRoutine
        fields = [
            "id",
            "name",
            "version",
            "is_current",
            "weekly_rest_days",
            "coach",
            "days"
        ]

    def get_coach(self, obj):
        return {
            "id": obj.coach_id,
            "full_name": obj.coach.user.get_full_name(),
        }
