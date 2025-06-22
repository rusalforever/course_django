import calendar
from datetime import date

from django import forms
from django.core.exceptions import ValidationError
from django.forms import ChoiceField

from common.enums import WorkDayEnum
from hr.models import Employee


WorkDayChoices = [(tag.name, tag.value) for tag in WorkDayEnum]


class EmployeeForm(forms.ModelForm):
    class Meta:
        model = Employee
        fields = ('username', 'first_name', 'last_name', 'email', 'position')


class SalaryForm(forms.Form):
    employee = forms.ModelChoiceField(
        queryset=Employee.objects.all(),
        required=False,
        empty_label="--- Choose employee ---",
        widget = forms.Select(attrs={'class': 'form-control'})
    )

    def __init__(self, *args, **kwargs):
        super(SalaryForm, self).__init__(*args, **kwargs)

        today = date.today()
        _, num_days = calendar.monthrange(today.year, today.month)

        for day in range(1, num_days + 1):
            weekday_name = calendar.day_name[calendar.weekday(today.year, today.month, day)]
            field_name = f'day_{day}'

            common_attrs = {'class': 'form-control'}

            if calendar.weekday(today.year, today.month, day) >= 5:  # Saturday and Sunday
                self.fields[field_name] = ChoiceField(
                    label=f'{day} - {weekday_name}',
                    choices=[(WorkDayEnum.WEEKEND.name, WorkDayEnum.WEEKEND.value)],
                    initial=WorkDayEnum.WEEKEND.name,
                    widget=forms.Select(attrs=common_attrs)
                )
            else:
                self.fields[field_name] = ChoiceField(
                    label=f'{day} - {weekday_name}',
                    choices=WorkDayChoices,
                    initial=WorkDayEnum.WORKING_DAY.name,
                    widget=forms.Select(attrs=common_attrs)
                )

    def clean_employee(self):
        employee_data = self.cleaned_data.get('employee')

        if not employee_data:
            raise ValidationError("Please select an employee.")

        return employee_data

    def clean(self):
        cleaned_data = super().clean()

        sick_days_count = 0
        holidays_count = 0

        for field_name, value in cleaned_data.items():
            if field_name.startswith('day_') and value == WorkDayEnum.SICK_DAY.name:
                sick_days_count += 1
            elif field_name.startswith('day_') and value == WorkDayEnum.HOLIDAY.name:
                holidays_count += 1

        if sick_days_count > 5:
            raise forms.ValidationError(
                "No more than 5 sick days per month are allowed."
            )

        if holidays_count > 3:
            raise forms.ValidationError(
                "No more than 3 holidays per month are allowed."
            )

        return cleaned_data
