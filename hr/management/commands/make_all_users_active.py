import logging

from django.core.management.base import BaseCommand

from hr.models import Employee

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Set "is_active" as True for all employees'  # noqa: A003

    def handle(self, *args, **kwargs):
        # Filter the is_active status
        statuses = Employee.objects.filter(is_active=False)
        # Update the "paid" field for the filtered instances
        statuses.update(is_active=True)


        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully set "is_active" to True for {len(statuses)} inactive employees',
            ),
        )
