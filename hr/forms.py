import calendar
from datetime import date

from django import forms
from django.forms import ChoiceField

from common.enums import WorkDayEnum
from hr.models import Employee
from django.core.exceptions import ValidationError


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
            raise ValidationError('Employee is required')
        return employee

    def clean(self):
        cleaned_data = super(SalaryForm, self).clean()

        sick_day_count = 0
        holiday_count = 0

        for field_name, value in cleaned_data.items():
            if field_name.startswith('day_'):
                if value == WorkDayEnum.SICK_DAY.name:
                    sick_day_count += 1
                elif value == WorkDayEnum.HOLIDAY.name:
                    holiday_count += 1

        if sick_day_count > 5:
            raise ValidationError("Sick days limit 5 is exceeded!")
        if holiday_count > 3:
            raise ValidationError("Holidays limit 3 is exceeded!")

        return cleaned_data
