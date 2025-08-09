from django.contrib.messages import get_messages
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import (
    Client,
    TestCase,
)
from django.urls import reverse
from PIL import Image
from io import BytesIO

from hr.models import Employee
from hr.tests.factories import (
    EmployeeFactory,
    PositionFactory,
)


def create_dummy_image():
    """Helper function to create a dummy image for tests."""
    image = Image.new('RGB', (100, 100), color='red')
    image_io = BytesIO()
    image.save(image_io, 'jpeg')
    image_io.seek(0)
    return SimpleUploadedFile('dummy_avatar.jpg', image_io.read(), content_type='image/jpeg')


def create_dummy_cv():
    """Helper function to create a dummy CV for tests."""
    return SimpleUploadedFile('dummy_cv.txt', b'dummy content', 'text/plain')


class EmployeeListViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.employees = EmployeeFactory.create_batch(10)
        self.client.force_login(self.employees[0])
        self.url = reverse('hr:employee_list')

    def test_access_employee_list(self):
        # response = self.client.get(self.url)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)

    def test_employee_list_content(self):
        # response = self.client.get(self.url, )
        response = self.client.get(self.url )
        self.assertTrue('employees' in response.context)
        self.assertEqual(len(response.context['employees']), 10)

    def test_employee_search(self):
        search_query = self.employees[0].first_name
        # response = self.client.get(f'{self.url}?search={search_query}')
        response = self.client.get(f'{self.url}?search={search_query}')
        self.assertTrue(len(response.context['employees']), 1)
        self.assertEqual(response.context['employees'][0].first_name, search_query)


class EmployeeCreateViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.admin_user = EmployeeFactory(is_staff=True, is_superuser=True)
        self.non_admin_user = EmployeeFactory(is_staff=False, is_superuser=False)
        self.employee = EmployeeFactory()
        self.position = PositionFactory()
        self.url = reverse('hr:employee_create')

    def test_successful_employee_creation(self):
        self.client.force_login(self.admin_user)
        username = 'newuser'
        employee_data = {
            'username': username,
            'first_name': 'John',
            'last_name': 'Doe',
            'email': 'johndoe@example.com',
            'position': self.position.id,
        }
        # response = self.client.post(self.url, employee_data)
        response = self.client.post(self.url, employee_data)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Employee.objects.filter(username=username).exists())

    def test_create_employee_by_non_admin(self):
        self.client.force_login(self.non_admin_user)
        username = 'newuser'
        employee_data = {
            'username': username,
            'first_name': 'John',
            'last_name': 'Doe',
            'email': 'johndoe@example.com',
            'position': self.position.id,
        }
        response = self.client.post(self.url, employee_data)
        # response = self.client.post(self.url, employee_data)
        self.assertNotEqual(response.status_code, 302)
        self.assertFalse(Employee.objects.filter(username=username).exists())

    def test_successful_employee_creation_message(self):
        self.client.force_login(self.admin_user)
        username = 'newuser'
        employee_data = {
            'username': username,
            'first_name': 'John',
            'last_name': 'Doe',
            'email': 'johndoe@example.com',
            'position': self.position.id,
        }
        # response = self.client.post(self.url, employee_data)
        response = self.client.post(self.url, employee_data)
        messages = list(get_messages(response.wsgi_request))
        self.assertEqual(len(messages), 1)
        self.assertEqual(str(messages[0]), 'Працівника успішно створено.')


class EmployeeProfileViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.admin_user = EmployeeFactory(is_staff=True, is_superuser=True)
        self.non_admin_user = EmployeeFactory()
        self.employee = EmployeeFactory(avatar=create_dummy_image(), cv=create_dummy_cv())
        self.url = reverse('hr:employee_profile', kwargs={'pk': self.employee.pk})

    def test_access_employee_profile_by_admin(self):
        self.client.force_login(self.admin_user)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'employee_profile.html')

    def test_access_employee_profile_by_non_admin(self):
        self.client.force_login(self.non_admin_user)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 403)

    def test_employee_profile_content(self):
        self.client.force_login(self.admin_user)
        response = self.client.get(self.url)
        self.assertTrue('employee' in response.context)
        self.assertEqual(response.context['employee'], self.employee)


class EmployeeUpdateViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.admin_user = EmployeeFactory(is_staff=True, is_superuser=True)
        self.non_admin_user = EmployeeFactory()
        self.employee = EmployeeFactory(avatar=create_dummy_image(), cv=create_dummy_cv())
        self.position = PositionFactory()
        self.url = reverse('hr:employee_update', kwargs={'pk': self.employee.pk})

    def test_update_employee_by_admin(self):
        self.client.force_login(self.admin_user)
        updated_data = {
            'username': self.employee.username,
            'first_name': 'Updated by Admin',
            'last_name': self.employee.last_name,
            'email': self.employee.email,
            'position': self.position.id,
        }
        response = self.client.post(self.url, updated_data)
        self.assertEqual(response.status_code, 302)
        self.employee.refresh_from_db()
        self.assertEqual(self.employee.first_name, 'Updated by Admin')

    def test_update_employee_by_non_admin(self):
        self.client.force_login(self.non_admin_user)
        updated_data = {
            'first_name': 'Should Not Update',
            'position': self.position.id,
        }
        response = self.client.post(self.url, updated_data)
        self.assertEqual(response.status_code, 403)
        self.employee.refresh_from_db()
        self.assertNotEqual(self.employee.first_name, 'Should Not Update')

    def test_get_update_view_by_admin(self):
        self.client.force_login(self.admin_user)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'employee_form.html')


class EmployeeDeleteViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.admin_user = EmployeeFactory(is_staff=True, is_superuser=True)
        self.non_admin_user = EmployeeFactory()
        self.employee_to_delete = EmployeeFactory()
        self.url = reverse('hr:employee_delete', kwargs={'pk': self.employee_to_delete.pk})

    def test_delete_employee_by_admin(self):
        self.client.force_login(self.admin_user)
        response = self.client.post(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Employee.objects.filter(pk=self.employee_to_delete.pk).exists())

    def test_delete_employee_by_non_admin(self):
        self.client.force_login(self.non_admin_user)
        response = self.client.post(self.url)
        self.assertEqual(response.status_code, 403)
        self.assertTrue(Employee.objects.filter(pk=self.employee_to_delete.pk).exists())

    def test_get_delete_view_by_admin(self):
        self.client.force_login(self.admin_user)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'employee_confirm_delete.html')
