from datetime import date
from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient
from .models import StudentProfile, InternshipRequest

User = get_user_model()


class InternshipAPITests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="student1", password="testpass123")
        self.profile = StudentProfile.objects.create(
            user=self.user, student_id="STU001", gpa="3.25", major="IT"
        )
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

    def test_create_request(self):
        response = self.client.post("/api/v1/requests/", {
            "student": self.profile.id,
            "company_name": "TechCorp",
            "position": "Developer Intern",
            "start_date": "2027-01-10",
            "end_date": "2027-03-10",
        }, format="json")
        self.assertEqual(response.status_code, 201)

    def test_reject_invalid_date_range(self):
        response = self.client.post("/api/v1/requests/", {
            "student": self.profile.id,
            "company_name": "TechCorp",
            "position": "Developer Intern",
            "start_date": "2027-03-10",
            "end_date": "2027-01-10",
        }, format="json")
        self.assertEqual(response.status_code, 400)
