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
    employee = forms.ModelChoiceField(queryset=Employee.objects.all())

    def __init__(self, *args, **kwargs):
        super(SalaryForm, self).__init__(*args, **kwargs)

        today = date.today()
        _, num_days = calendar.monthrange(today.year, today.month)

        for day in range(1, num_days + 1):
            weekday_name = calendar.day_name[calendar.weekday(today.year, today.month, day)]
            field_name = f'day_{day}'

            if calendar.weekday(today.year, today.month, day) >= 5:  # Saturday and Sunday
                self.fields[field_name] = ChoiceField(
                    label=f'{day} - {weekday_name}',
                    choices=[(WorkDayEnum.WEEKEND.name, WorkDayEnum.WEEKEND.value)],
                    initial=WorkDayEnum.WEEKEND.name,
                )
            else:
                self.fields[field_name] = ChoiceField(
                    label=f'{day} - {weekday_name}',
                    choices=WorkDayChoices,
                    initial=WorkDayEnum.WORKING_DAY.name,
                )

    def clean_employee(self):
        employee = self.cleaned_data.get('employee')
        if not employee:
            raise ValidationError("Employee must be selected.")
        return employee

    def clean(self):
        cleaned_data = super().clean()
        days_dict = {
            key: value
            for key, value in cleaned_data.items()
            if key.startswith("day_")
        }

        sick_days = len([
            val for val in days_dict.values()
            if val == WorkDayEnum.SICK_DAY.name
        ])

        holidays = len([
            val for val in days_dict.values()
            if val == WorkDayEnum.HOLIDAY.name
        ])

        if sick_days > 5:
            raise ValidationError("You cannot have more than 5 sick days.")

        if holidays > 3:
            raise ValidationError("You cannot have more than 3 holidays.")

        return cleaned_data