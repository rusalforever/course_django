from django.contrib.auth.mixins import UserPassesTestMixin
from django.core.exceptions import PermissionDenied


class UserIsAdminMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_superuser

class EmployeeHasPositionMixin:
    def dispatch(self, request, *args, **kwargs):
        obj = self.get_object()

        if not obj.position:
            raise PermissionDenied("Employee don't have position.")

        return super().dispatch(request, *args, **kwargs)