from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter

from .models import StudentProfile, InternshipRequest
from .serializers import StudentProfileSerializer, InternshipRequestSerializer
from .permissions import IsStudentOrReadOnly


class StudentProfileViewSet(viewsets.ModelViewSet):
    queryset = StudentProfile.objects.select_related("user").all()
    serializer_class = StudentProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_staff:
            return StudentProfile.objects.select_related("user").all()
        return StudentProfile.objects.select_related("user").filter(user=user)


class InternshipRequestViewSet(viewsets.ModelViewSet):
    queryset = InternshipRequest.objects.select_related("student__user").all()
    serializer_class = InternshipRequestSerializer
    permission_classes = [IsStudentOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ["status"]
    search_fields = ["company_name"]

    def get_queryset(self):
        queryset = InternshipRequest.objects.select_related("student__user").all()
        user = self.request.user
        if user.is_authenticated and not user.is_staff:
            return queryset.filter(student__user=user)
        return queryset

    def perform_create(self, serializer):
        # The standard lab payload may specify a student ID. Enforce ownership
        # for non-staff users so a student cannot create a request for another.
        student = serializer.validated_data.get("student")
        if student and not self.request.user.is_staff and student.user_id != self.request.user.id:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("You can create requests only for your own student profile.")
        serializer.save()

    @action(detail=True, methods=["post"], url_path="approve")
    def approve_request(self, request, pk=None):
        internship_req = self.get_object()
        if not request.user.is_staff:
            return Response(
                {"detail": "Only staff users can approve internship requests."},
                status=status.HTTP_403_FORBIDDEN,
            )
        internship_req.status = "APPROVED"
        internship_req.save()
        serializer = self.get_serializer(internship_req)
        return Response({
            "message": "Internship request successfully approved.",
            "data": serializer.data,
        }, status=status.HTTP_200_OK)

    @action(detail=True, methods=["post"], url_path="reject")
    def reject_request(self, request, pk=None):
        internship_req = self.get_object()
        if not request.user.is_staff:
            return Response(
                {"detail": "Only staff users can reject internship requests."},
                status=status.HTTP_403_FORBIDDEN,
            )
        internship_req.status = "REJECTED"
        internship_req.save()
        serializer = self.get_serializer(internship_req)
        return Response({
            "message": "Internship request successfully rejected.",
            "data": serializer.data,
        }, status=status.HTTP_200_OK)
