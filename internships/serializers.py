from django.contrib.auth import get_user_model
from django.db import transaction
from rest_framework import serializers
from .models import StudentProfile, InternshipRequest

User = get_user_model()


class StudentProfileSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(source="user.get_full_name", read_only=True)
    email = serializers.EmailField(source="user.email", read_only=True)

    class Meta:
        model = StudentProfile
        fields = ["id", "student_id", "full_name", "email", "gpa", "major"]

    def validate_gpa(self, value):
        if value < 2.00:
            raise serializers.ValidationError(
                "GPA must be at least 2.00 to apply for an internship."
            )
        if value > 4.00:
            raise serializers.ValidationError("GPA cannot be greater than 4.00.")
        return value


class NestedStudentProfileSerializer(serializers.Serializer):
    """
    Challenge A input format. Creates or updates a Django User and its
    StudentProfile from nested JSON. Required when no existing student ID
    is supplied in the internship request payload.
    """
    username = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    first_name = serializers.CharField(max_length=150, required=False, allow_blank=True)
    last_name = serializers.CharField(max_length=150, required=False, allow_blank=True)
    student_id = serializers.CharField(max_length=20)
    gpa = serializers.DecimalField(max_digits=3, decimal_places=2)
    major = serializers.CharField(max_length=100)

    def validate_gpa(self, value):
        if value < 2.00:
            raise serializers.ValidationError(
                "GPA must be at least 2.00 to apply for an internship."
            )
        if value > 4.00:
            raise serializers.ValidationError("GPA cannot be greater than 4.00.")
        return value

    def validate_username(self, value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("This username is already in use.")
        return value

    def validate_student_id(self, value):
        if StudentProfile.objects.filter(student_id=value).exists():
            raise serializers.ValidationError("This student ID is already in use.")
        return value

    @transaction.atomic
    def create(self, validated_data):
        password = User.objects.make_random_password() if hasattr(User.objects, "make_random_password") else "ChangeMe123!"
        user = User.objects.create_user(
            username=validated_data["username"],
            email=validated_data["email"],
            password=password,
            first_name=validated_data.get("first_name", ""),
            last_name=validated_data.get("last_name", ""),
        )
        return StudentProfile.objects.create(
            user=user,
            student_id=validated_data["student_id"],
            gpa=validated_data["gpa"],
            major=validated_data["major"],
        )


class InternshipRequestSerializer(serializers.ModelSerializer):
    # Standard Lab 07 pattern: send a StudentProfile primary-key ID when writing.
    student_detail = StudentProfileSerializer(source="student", read_only=True)

    # Challenge A: alternatively create a new StudentProfile through nested JSON.
    student_profile = NestedStudentProfileSerializer(write_only=True, required=False)

    class Meta:
        model = InternshipRequest
        fields = [
            "id",
            "student",
            "student_detail",
            "student_profile",
            "company_name",
            "position",
            "start_date",
            "end_date",
            "status",
            "created_at",
        ]
        read_only_fields = ["status", "created_at"]

    def validate(self, data):
        start_date = data.get("start_date", getattr(self.instance, "start_date", None))
        end_date = data.get("end_date", getattr(self.instance, "end_date", None))
        if start_date and end_date and end_date <= start_date:
            raise serializers.ValidationError({
                "end_date": "End date must be strictly after the start date."
            })
        if data.get("student") and data.get("student_profile"):
            raise serializers.ValidationError(
                "Provide either 'student' or 'student_profile', not both."
            )
        return data

    @transaction.atomic
    def create(self, validated_data):
        nested_student_data = validated_data.pop("student_profile", None)
        if nested_student_data:
            student = NestedStudentProfileSerializer().create(nested_student_data)
            validated_data["student"] = student
        if "student" not in validated_data:
            raise serializers.ValidationError(
                {"student": "Provide an existing student ID or nested student_profile."}
            )
        return InternshipRequest.objects.create(**validated_data)

    @transaction.atomic
    def update(self, instance, validated_data):
        nested_student_data = validated_data.pop("student_profile", None)
        if nested_student_data:
            # Update the related profile and user for Challenge A.
            profile = instance.student
            user = profile.user
            user.username = nested_student_data.get("username", user.username)
            user.email = nested_student_data.get("email", user.email)
            user.first_name = nested_student_data.get("first_name", user.first_name)
            user.last_name = nested_student_data.get("last_name", user.last_name)
            user.save()
            profile.student_id = nested_student_data.get("student_id", profile.student_id)
            profile.gpa = nested_student_data.get("gpa", profile.gpa)
            profile.major = nested_student_data.get("major", profile.major)
            profile.save()

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance
