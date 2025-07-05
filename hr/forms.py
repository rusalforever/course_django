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
    employee = forms.ModelChoiceField(
        queryset=Employee.objects.all()
    )

    def clean_employee(self):
        data = self.cleaned_data['employee']
        if data.last_name == '' or data.last_name is None:
            raise ValidationError('Please select an employee name')

        return data

    def clean(self):
        cleaned_data = super().clean()

        sick_days_count = sum(1 for field_name, value in cleaned_data.items()
                              if field_name.startswith('day_') and value == WorkDayEnum.SICK_DAY.name)

        holidays_count = sum(1 for field_name, value in cleaned_data.items()
                             if field_name.startswith('day_') and value == WorkDayEnum.HOLIDAY.name)

        if sick_days_count > 5:
            raise forms.ValidationError(
                f"Cannot be more than 5 sick days. Counted sick days: {sick_days_count}"
            )

        if holidays_count > 3:
            raise forms.ValidationError(
                f"Cannot be more than 3 holidays. Counted holidays: {holidays_count}"
            )

        return cleaned_data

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
