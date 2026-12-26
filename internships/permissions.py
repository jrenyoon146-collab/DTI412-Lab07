from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsStudentOrReadOnly(BasePermission):
    """
    Authenticated users may read. A student may create a request for their
    own profile and may update/delete only their own requests.
    Staff users may manage all requests.
    """

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated)

    def has_object_permission(self, request, view, obj):
        if request.user.is_staff:
            return True
        if request.method in SAFE_METHODS:
            return True
        try:
            return obj.student.user_id == request.user.id
        except AttributeError:
            return False
