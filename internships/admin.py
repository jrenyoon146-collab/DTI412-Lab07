from django.contrib import admin
from .models import StudentProfile, InternshipRequest

@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ("student_id", "user", "gpa", "major")
    search_fields = ("student_id", "user__username", "user__email")

@admin.register(InternshipRequest)
class InternshipRequestAdmin(admin.ModelAdmin):
    list_display = ("company_name", "position", "student", "status", "start_date", "end_date")
    list_filter = ("status",)
    search_fields = ("company_name", "position", "student__student_id")
