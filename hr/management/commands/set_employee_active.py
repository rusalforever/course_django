from django.core.management.base import BaseCommand
from hr.models import Employee

class Command(BaseCommand):
    help = "Make all employees active (is_active=True)"

    def handle(self, *args, **kwargs):
        updated_count = Employee.objects.filter(is_active=False).update(is_active=True)
        self.stdout.write(self.style.SUCCESS(f"{updated_count} employees made active."))