from django.contrib.auth.mixins import UserPassesTestMixin
from django.db.models import Q, When, Case, Value, CharField
from django.shortcuts import (
    get_object_or_404,
    redirect,
    render,
)
from django.urls import reverse
from django.views import View

from hr.forms import EmployeeForm
from hr.models import Employee, Department, Position


def user_is_superadmin(user) -> bool:
    return user.is_superuser


class EmployeeListView(View):
    def get(self, request):
        search = request.GET.get("search", "")
        employees = Employee.objects.all()

        if search:
            employees = employees.filter(
                Q(first_name__icontains=search)
                | Q(last_name__icontains=search)
                | Q(position__title__icontains=search),
            )

        context = {"employees": employees}
        return render(request, "employee_list.html", context)


class EmployeeCreateView(UserPassesTestMixin, View):
    def get(self, request):
        form = EmployeeForm()
        return render(request, "employee_form.html", {"form": form})

    def post(self, request):
        form = EmployeeForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect(reverse("employee_list"))
        return render(request, "employee_form.html", {"form": form})

    def test_func(self):
        return user_is_superadmin(self.request.user)


class EmployeeUpdateView(UserPassesTestMixin, View):
    def get(self, request, pk):
        employee = get_object_or_404(Employee, pk=pk)
        form = EmployeeForm(instance=employee)
        return render(request, "employee_form.html", {"form": form})

    def post(self, request, pk):
        employee = get_object_or_404(Employee, pk=pk)
        form = EmployeeForm(request.POST, instance=employee)
        if form.is_valid():
            form.save()
            return redirect(reverse("employee_list"))
        return render(request, "employee_form.html", {"form": form})

    def test_func(self):
        return user_is_superadmin(self.request.user)


class EmployeeDeleteView(UserPassesTestMixin, View):
    def get(self, request, pk):
        employee = get_object_or_404(Employee, pk=pk)
        return render(request, "employee_confirm_delete.html", {"object": employee})

    def post(self, request, pk):
        employee = get_object_or_404(Employee, pk=pk)
        employee.delete()
        return redirect(reverse("employee_list"))

    def test_func(self):
        return user_is_superadmin(self.request.user)


class HomeworkQueryset(UserPassesTestMixin, View):
    """View для демонстрации различных ORM запросов Django."""

    def get(self, request):
        active_positions = Position.objects.filter(is_active=True).count()

        active_positions_or_hr = Position.objects.filter(
            Q(is_active=True) | Q(department__name__icontains='hr')
        ).select_related('department')

        departments_with_managers = Position.objects.filter(is_manager=True).values('department__name').distinct()

        positions_activity_info = Position.objects.annotate(
            status=Case(
                When(is_active=True, then=Value('is active')),
                When(is_active=False, then=Value('is not active')),
                output_field=CharField()
            )
        ).values('title', 'status').order_by('title')

        departments = (
            Department.objects
            .filter(position__is_manager=True)
            .order_by('name')
            .distinct()
        )

        context = {
            "departments": departments,
            "active_positions": active_positions,
            "active_positions_or_hr": active_positions_or_hr,
            "departments_with_managers": departments_with_managers,
            "positions_activity_info": positions_activity_info,
        }

        print(departments_with_managers)

        return render(request, "homework_queryset.html", context)

    def test_func(self):
        return user_is_superadmin(self.request.user)
