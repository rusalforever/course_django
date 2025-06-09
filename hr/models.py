from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError


class Department(models.Model):
    name = models.CharField(max_length=200)
    parent_department = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return self.name


class Position(models.Model):
    title = models.CharField(max_length=200)
    department = models.ForeignKey('Department', on_delete=models.CASCADE)
    is_manager = models.BooleanField(default=False)
    job_description = models.TextField(null=True, blank=True, verbose_name="Опис посадових обов'язків")

    def save(self, *args, **kwargs):
        if self.is_manager:
            other_managers_query = Position.objects.filter(
                department=self.department,
                is_manager=True
            )

            if self.pk:
                other_managers_query = other_managers_query.exclude(pk=self.pk)

            if other_managers_query.exists():
                raise ValidationError(f"Manager already exists in the {self.department.name} department.")
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class Employee(AbstractUser):
    hire_date = models.DateField(null=True, blank=True)
    birth_date = models.DateField(null=True, blank=True)
    position = models.ForeignKey('Position', on_delete=models.SET_NULL, null=True, blank=True)
    phone_number = models.CharField(max_length=20, null=True, blank=True)


class Company(models.Model):
    name = models.CharField(max_length=255, verbose_name="Назва компанії", unique=True)
    address = models.CharField(max_length=255, verbose_name="Адреса компанії")
    email = models.EmailField(verbose_name="Електронна адреса компанії", unique=True)
    tax_code = models.CharField(max_length=50, verbose_name="Податковий код компанії", unique=True)

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.pk and Company.objects.exists():
            raise ValidationError('There can be only one Company instance.')
        return super(Company, self).save(*args, **kwargs)
