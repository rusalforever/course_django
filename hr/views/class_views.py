from django.contrib.auth.mixins import UserPassesTestMixin
from django.db.models import Q
from django.shortcuts import (
    get_object_or_404,
    redirect,
    render,
)
from django.urls import reverse
from django.views import View

from hr.forms import EmployeeForm
from hr.models import Employee
from hr.models import Department, Position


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



class DepartmentAndPositionData(UserPassesTestMixin, View):
    def get (self, request):
        departments_with_managers = Department.objects.filter(
            position__is_manager=True
        ).order_by("name").distinct()

        active_position_count = Position.objects.filter(is_active=True).count()

        active_or_hr_positions = Position.objects.filter(
            Q(is_active=True) | Q(department__name="HR")
        )

        department_names_with_managers = Department.objects.filter(
            position__is_manager=True
        ).values("name").distinct()

        position_titles_and_activity = Position.objects.order_by("title").values("title", "is_active")

        context = {
            "departments_with_managers": departments_with_managers,
            "active_position_count": active_position_count,
            "active_or_hr_positions": active_or_hr_positions,
            "department_names_with_managers": department_names_with_managers,
            "position_titles_and_activity": position_titles_and_activity,
        }

        return render(request, "company_data.html", context)

    def test_func(self):
        return user_is_superadmin(self.request.user)

