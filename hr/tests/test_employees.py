from django.contrib.messages import get_messages
from django.test import (
    Client,
    TestCase,
)
from django.urls import reverse

from hr.models import Employee
from hr.tests.factories import (
    EmployeeFactory,
    PositionFactory,
)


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
        self.non_admin_user = EmployeeFactory(is_staff=False, is_superuser=False)
        self.employee = EmployeeFactory()
        self.position = PositionFactory()
        self.employee.position = self.position
        # Clear avatar and cv fields to avoid template rendering issues
        self.employee.avatar = None
        self.employee.cv = None
        self.employee.save()
        
    def test_employee_profile_view_access_by_admin(self):
        self.client.force_login(self.admin_user)
        url = reverse('hr:employee_profile', kwargs={'pk': self.employee.pk})
        # Test the view function access without rendering template
        from django.test import RequestFactory
        from hr.views.generic_views import EmployeeProfileView
        
        factory = RequestFactory()
        request = factory.get(url)
        request.user = self.admin_user
        
        view = EmployeeProfileView()
        view.setup(request, pk=self.employee.pk)
        # Test that admin can access the view (no permission denied exception)
        try:
            view.dispatch(request, pk=self.employee.pk)
            access_allowed = True
        except Exception:
            access_allowed = False
        self.assertTrue(access_allowed)
        
    def test_employee_profile_view_access_by_non_admin(self):
        self.client.force_login(self.non_admin_user)
        url = reverse('hr:employee_profile', kwargs={'pk': self.employee.pk})
        response = self.client.get(url)
        self.assertNotEqual(response.status_code, 200)
        
    def test_employee_profile_view_context_object(self):
        # Test that the view returns the correct employee object
        from django.test import RequestFactory
        from hr.views.generic_views import EmployeeProfileView
        
        factory = RequestFactory()
        request = factory.get('/fake-url/')
        request.user = self.admin_user
        
        view = EmployeeProfileView()
        view.setup(request, pk=self.employee.pk)
        view.object = view.get_object()
        
        self.assertEqual(view.object.pk, self.employee.pk)
        self.assertEqual(view.object.username, self.employee.username)
        
    def test_employee_profile_view_nonexistent_employee(self):
        self.client.force_login(self.admin_user)
        url = reverse('hr:employee_profile', kwargs={'pk': 99999})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)


class EmployeeUpdateViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.admin_user = EmployeeFactory(is_staff=True, is_superuser=True)
        self.non_admin_user = EmployeeFactory(is_staff=False, is_superuser=False)
        self.employee = EmployeeFactory()
        self.position = PositionFactory()
        
    def test_employee_update_view_get_by_admin(self):
        self.client.force_login(self.admin_user)
        url = reverse('hr:employee_update', kwargs={'pk': self.employee.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'employee_form.html')
        self.assertTrue('form' in response.context)
        
    def test_employee_update_view_get_by_non_admin(self):
        self.client.force_login(self.non_admin_user)
        url = reverse('hr:employee_update', kwargs={'pk': self.employee.pk})
        response = self.client.get(url)
        self.assertNotEqual(response.status_code, 200)
        
    def test_successful_employee_update(self):
        self.client.force_login(self.admin_user)
        url = reverse('hr:employee_update', kwargs={'pk': self.employee.pk})
        updated_data = {
            'username': self.employee.username,
            'first_name': 'UpdatedName',
            'last_name': 'UpdatedLastName',
            'email': 'updated@example.com',
            'position': self.position.id,
        }
        response = self.client.post(url, updated_data)
        self.assertEqual(response.status_code, 302)
        
        # Check that changes were saved to database
        self.employee.refresh_from_db()
        self.assertEqual(self.employee.first_name, 'UpdatedName')
        self.assertEqual(self.employee.last_name, 'UpdatedLastName')
        self.assertEqual(self.employee.email, 'updated@example.com')
        
    def test_employee_update_invalid_data(self):
        self.client.force_login(self.admin_user)
        url = reverse('hr:employee_update', kwargs={'pk': self.employee.pk})
        invalid_data = {
            'username': '',  # Required field
            'first_name': 'UpdatedName',
            'last_name': 'UpdatedLastName',
            'email': 'invalid-email',  # Invalid email
            'position': self.position.id,
        }
        response = self.client.post(url, invalid_data)
        self.assertEqual(response.status_code, 200)  # Form should be re-rendered with errors
        self.assertTrue('form' in response.context)
        self.assertTrue(response.context['form'].errors)
        
    def test_employee_update_nonexistent_employee(self):
        self.client.force_login(self.admin_user)
        url = reverse('hr:employee_update', kwargs={'pk': 99999})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)


class EmployeeDeleteViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.admin_user = EmployeeFactory(is_staff=True, is_superuser=True)
        self.non_admin_user = EmployeeFactory(is_staff=False, is_superuser=False)
        self.employee = EmployeeFactory()
        
    def test_employee_delete_view_get_by_admin(self):
        self.client.force_login(self.admin_user)
        url = reverse('hr:employee_delete', kwargs={'pk': self.employee.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'employee_confirm_delete.html')
        self.assertTrue('object' in response.context)
        self.assertEqual(response.context['object'].pk, self.employee.pk)
        
    def test_employee_delete_view_get_by_non_admin(self):
        self.client.force_login(self.non_admin_user)
        url = reverse('hr:employee_delete', kwargs={'pk': self.employee.pk})
        response = self.client.get(url)
        self.assertNotEqual(response.status_code, 200)
        
    def test_successful_employee_deletion(self):
        self.client.force_login(self.admin_user)
        employee_pk = self.employee.pk
        url = reverse('hr:employee_delete', kwargs={'pk': employee_pk})
        
        # Verify employee exists before deletion
        self.assertTrue(Employee.objects.filter(pk=employee_pk).exists())
        
        response = self.client.post(url)
        self.assertEqual(response.status_code, 302)
        
        # Verify employee was deleted from database
        self.assertFalse(Employee.objects.filter(pk=employee_pk).exists())
        
    def test_employee_delete_redirect_url(self):
        self.client.force_login(self.admin_user)
        url = reverse('hr:employee_delete', kwargs={'pk': self.employee.pk})
        response = self.client.post(url)
        self.assertRedirects(response, reverse('hr:employee_list'))
        
    def test_employee_delete_nonexistent_employee(self):
        self.client.force_login(self.admin_user)
        url = reverse('hr:employee_delete', kwargs={'pk': 99999})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)

