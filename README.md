# DTI412 Lab 07 — Complete CRUD API using DRF ModelViewSet and Routers

This project follows the uploaded **DTI412 Lab 07** manual and includes Parts 1–5 plus Advanced Challenges A–C.

## Included
- `StudentProfile` and `InternshipRequest` models
- ModelSerializers, nested read representation, GPA and date validation
- `ModelViewSet` CRUD endpoints
- `approve` and `reject` custom actions
- `DefaultRouter` URL registration
- Postman collection
- Challenge A: create/update a student profile through nested JSON (`student_profile`)
- Challenge B: filter by status and search by company name
- Challenge C: custom `IsStudentOrReadOnly` permission

## 1. Open the project
Extract the ZIP file, open the `DTI412_Lab07_Complete` folder in VS Code or PyCharm, then open Terminal in that folder.

## 2. Create and activate a virtual environment

### macOS
```bash
python3 -m venv venv
source venv/bin/activate
```

### Windows
```bash
python -m venv venv
venv\\Scripts\\activate
```

## 3. Install packages
```bash
pip install -r requirements.txt
```

## 4. Create database tables
```bash
python manage.py migrate
```

## 5. Create an admin account
```bash
python manage.py createsuperuser
```
Follow the prompts. Use this staff account to approve/reject requests and manage all records.

## 6. Start the server
```bash
python manage.py runserver
```

Open:
- API root: http://127.0.0.1:8000/api/v1/
- Students: http://127.0.0.1:8000/api/v1/students/
- Requests: http://127.0.0.1:8000/api/v1/requests/
- Admin: http://127.0.0.1:8000/admin/

The API requires authentication. Use the DRF browsable API login link or Postman Basic Auth with a Django username and password.

## 7. Create a student profile
Log in as a staff/admin user and POST to `/api/v1/students/`:
```json
{
  "student_id": "STU001",
  "gpa": "3.25",
  "major": "Information Technology"
}
```
**Important:** The student serializer in the lab manual exposes the `user` relationship as read-only indirectly; to create profiles through this endpoint, the simplest setup is to create a Django user in Admin first and then use the Django shell to associate it. In this complete project, create the profile from the shell:

```bash
python manage.py shell
```
```python
from django.contrib.auth import get_user_model
from internships.models import StudentProfile
User = get_user_model()
u = User.objects.create_user(username="student1", password="testpass123", email="student1@example.com", first_name="Student", last_name="One")
StudentProfile.objects.create(user=u, student_id="STU001", gpa="3.25", major="Information Technology")
exit()
```

Then log in as `student1` in the API.

## 8. Create an internship request (standard Lab 07 pattern)
POST `/api/v1/requests/`:
```json
{
  "student": 1,
  "company_name": "TechCorp",
  "position": "Developer Intern",
  "start_date": "2027-01-10",
  "end_date": "2027-03-10"
}
```
Use the actual student profile ID returned by the students endpoint or shown in the database.

## 9. Test CRUD
- GET `/api/v1/requests/` — list
- GET `/api/v1/requests/1/` — retrieve
- POST `/api/v1/requests/` — create
- PUT `/api/v1/requests/1/` — full update
- PATCH `/api/v1/requests/1/` — partial update
- DELETE `/api/v1/requests/1/` — delete

## 10. Custom actions
Staff user only:
- POST `/api/v1/requests/1/approve/`
- POST `/api/v1/requests/1/reject/`

## 11. Challenge B — Search and Filter
- `/api/v1/requests/?status=APPROVED`
- `/api/v1/requests/?search=TechCorp`

## 12. Challenge A — Writable nested serializer
POST `/api/v1/requests/` with `student_profile` instead of `student`:
```json
{
  "student_profile": {
    "username": "student_nested",
    "email": "nested@example.com",
    "first_name": "Nested",
    "last_name": "Student",
    "student_id": "STU002",
    "gpa": "3.40",
    "major": "Computer Science"
  },
  "company_name": "TechCorp",
  "position": "Backend Intern",
  "start_date": "2027-01-10",
  "end_date": "2027-03-10"
}
```
This creates a Django user with a generated initial password (`ChangeMe123!` on Django versions without the manager helper) and a StudentProfile. Change the password before real use. For the permission-protected request endpoint, submit as a staff user for this nested creation workflow.

## 13. Challenge C — Permissions
- Authenticated users can read.
- Students can create requests only for their own profile and can edit/delete only their own requests.
- Staff users can manage all requests and use approve/reject.

## 14. Run tests
```bash
python manage.py test
```

## Lab submission evidence (manual page 7)
Capture:
1. DRF Browsable API root showing router endpoints.
2. Postman `201 Created` for successful request creation.
3. Postman `400 Bad Request` for invalid date range.
4. Postman `200 OK` for the `/approve/` action.

Push the project to GitHub and submit the repository URL as required by your instructor.
