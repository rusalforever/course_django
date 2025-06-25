from django.core.management.base import BaseCommand
from hr.models import Employee

class Command(BaseCommand):
    help = 'Activate all employees (is_active=True)'

    def handle(self, *args, **kwargs):
        updated = Employee.objects.update(is_active=True)
        self.stdout.write(self.style.SUCCESS(f'Successful activated {updated} employees.'))