from django.core.management.base import BaseCommand
from hr.models import Employee


class Command(BaseCommand):
    help = "Sets the is_active flag to True for all employees."

    def handle(self, *args, **options):
        self.stdout.write("Starting to activate employees...")

        updated_count = Employee.objects.filter(is_active=False).update(is_active=True)

        if updated_count > 0:
            self.stdout.write(
                self.style.SUCCESS(
                    f"Successfully activated {updated_count} employees."
                )
            )
        else:
            self.stdout.write(
                self.style.NOTICE("All employees were already active. No changes made.")
            )
