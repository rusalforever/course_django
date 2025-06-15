from django.contrib.auth.decorators import user_passes_test
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import (
    get_object_or_404,
    redirect,
    render,
)
from django.urls import reverse

from hr.forms import EmployeeForm
from hr.models import Employee, Department, Position


def user_is_superadmin(user) -> bool:
    return user.is_superuser


@user_passes_test(user_is_superadmin)
def employee_list(request):
    search = request.GET.get("search", "")
    employees = Employee.objects.all()

    if search:
        employees = employees.filter(
            Q(first_name__icontains=search)
            | Q(last_name__icontains=search)
            | Q(position__title__icontains=search),
        )

    for employee in employees:
        print(employee.birth_date)

    context = {"employees": employees}
    return render(request, "employee_list.html", context)


@user_passes_test(user_is_superadmin)
def employee_create(request):
    if request.method == "POST":
        form = EmployeeForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect(reverse("employee_list"))
    else:
        form = EmployeeForm()
    return render(request, "employee_form.html", {"form": form})


@user_passes_test(user_is_superadmin)
def employee_update(request, pk):
    employee = get_object_or_404(Employee, pk=pk)
    if request.method == "POST":
        form = EmployeeForm(request.POST, instance=employee)
        if form.is_valid():
            form.save()
            return redirect(reverse("employee_list"))
    else:
        form = EmployeeForm(instance=employee)
    return render(request, "employee_form.html", {"form": form})


@user_passes_test(user_is_superadmin)
def employee_delete(request, pk):
    employee = get_object_or_404(Employee, pk=pk)
    if request.method == "POST":
        employee.delete()
        return redirect(reverse("employee_list"))
    return render(request, "employee_confirm_delete.html", {"object": employee})


@user_passes_test(user_is_superadmin)
def homework_querysets(request):
    results = []

    # Запит 1: Знайдіть усі відділи (Department), у яких є позиції менеджерів, та впорядкуйте їх за назвою відділу в алфавітному порядку.
    # Використовуйте filter() і order_by().
    departments_with_managers_qs = Department.objects.filter(
        position__is_manager=True
    ).distinct().order_by('name')

    departments_serialized_data = [
        {"id": dept.id, "name": dept.name}
        for dept in departments_with_managers_qs
    ]

    departments_data = {
        "query_name": "Departments with Managers",
        "description": "Відділи, у яких є позиції менеджерів, впорядковані за назвою.",
        "data": departments_serialized_data,
    }

    results.append(departments_data)


    # Запит 2: Знайдіть загальну кількість активних позицій (Position). Використовуйте filter() та count().
    positions_count_qs = Position.objects.filter(is_active=True).count()

    positions_count_data = {
        "query_name": "Total Active Positions",
        "description": "Загальна кількість активних позицій.",
        "data": positions_count_qs,
    }

    results.append(positions_count_data)


    # Запит 3: Виберіть усі позиції, які є активними або які належать до відділу з назвою "HR". Використовуйте filter() і OR (|).
    positions_hr_qs = Position.objects.filter(Q(is_active=True) | Q(department__name="HR"))
    positions_hr_serialized_data = []
    for position in positions_hr_qs:
        positions_hr_serialized_data.append(
            {
                "id": position.id,
                "title": position.title,
                "department": position.department.name,
                "is_active": position.is_active,
            }
        )

    positions_hr_data = {
    "query_name": "Active Positions OR Positions from HR Department",
    "description": "Позиції, які є активними або які належать до відділу з назвою \"HR\".",
    "data": positions_hr_serialized_data,
    }

    results.append(positions_hr_data)


    # Запит 4: Виберіть назви всіх відділів (Department), в яких є менеджери. Використовуйте filter() та values().
    departments_names_with_managers_qs = Department.objects.filter(
        position__is_manager=True,
        position__employee__isnull=False,
    ).values('name')

    departments_with_managers_names_serialized_data =  list(departments_names_with_managers_qs)

    departments_names_with_managers_qs_data = {
        "query_name": "Departments with Managers Names",
        "description": "Назви відділів, у яких є менеджери.",
        "data": departments_with_managers_names_serialized_data,
    }

    results.append(departments_names_with_managers_qs_data)


    # Запит 5: Виберіть усі позиції, відсортовані за назвою, але виводьте лише назву та інформацію про активність.
    # Використовуйте order_by() і values().
    positions_qs = Position.objects.order_by('title').values('title', 'is_active')

    positions_serialized_data = list(positions_qs)

    positions_qs_data = {
        "query_name": "Positions with Title and Is Active",
        "description": "Позиції, відсортовані за назвою.",
        "data": positions_serialized_data,
    }

    results.append(positions_qs_data)


    return JsonResponse(results, safe=False, json_dumps_params={'ensure_ascii': False, 'indent': 2})