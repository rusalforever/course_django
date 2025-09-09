from django.urls import reverse
from rest_framework import status
from rest_framework.test import (
    APIClient,
    APITestCase,
)

from hr.models import Employee, Position
from hr.tests.factories import (
    EmployeeFactory,
    PositionFactory,
)


class EmployeeAPITestCase(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = Employee.objects.create_user(username='testuser', password='testpassword', email='test@gmail.com')
        self.position = PositionFactory()
        self.client.force_authenticate(user=self.user)

    def test_get_employee_list(self):
        response = self.client.get(reverse('api-hr:employee-list'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_create_employee(self):
        data = {
            'username': 'newemployee',
            'first_name': 'Test',
            'last_name': 'Employee',
            'email': 'test@employee.com',
            'position': self.position.pk,
        }
        response = self.client.post(reverse('api-hr:employee-list'), data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_update_employee(self):
        employee = EmployeeFactory(position=self.position)
        data = {'first_name': 'Updated Name'}
        response = self.client.patch(reverse('api-hr:employee-detail', kwargs={'pk': employee.pk}), data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_delete_employee(self):
        employee = EmployeeFactory(position=self.position)
        response = self.client.delete(reverse('api-hr:employee-detail', kwargs={'pk': employee.pk}))
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_search_employee(self):
        response = self.client.get(reverse('api-hr:employee-list'), {'search': 'Test'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)


class PositionViewSetTestCase(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = Employee.objects.create_user(username='testuser', password='testpassword', email='test@gmail.com')
        self.admin_user = Employee.objects.create_user(username='adminuser', password='adminpassword', email='admin@gmail.com', is_staff=True, is_superuser=True)
        self.department = PositionFactory().department  # Create department through PositionFactory
        self.position = PositionFactory(department=self.department)
        self.client.force_authenticate(user=self.user)

    def test_get_position_list(self):
        """Test retrieving list of positions (GET request)"""
        response = self.client.get(reverse('api-hr:position-list'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(len(response.data) >= 1)  # At least our test position should be there

    def test_create_position(self):
        """Test creating a new position (POST request)"""
        data = {
            'title': 'Software Engineer',
            'department': self.department.id,
            'is_manager': False,
            'is_active': True,
            'job_description': 'Develops software applications',
            'monthly_rate': 5000
        }
        response = self.client.post(reverse('api-hr:position-list'), data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Position.objects.filter(title='Software Engineer').exists())
        
        # Verify the created position has correct data
        created_position = Position.objects.get(title='Software Engineer')
        self.assertEqual(created_position.department.id, self.department.id)
        self.assertEqual(created_position.job_description, 'Develops software applications')
        self.assertEqual(created_position.monthly_rate, 5000)

    def test_get_position_detail(self):
        """Test retrieving a specific position (GET request)"""
        response = self.client.get(reverse('api-hr:position-detail', kwargs={'pk': self.position.pk}))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['id'], self.position.pk)
        self.assertEqual(response.data['title'], self.position.title)

    def test_update_position_patch(self):
        """Test updating a position using PATCH request"""
        data = {
            'title': 'Senior Software Engineer',
            'monthly_rate': 6000
        }
        response = self.client.patch(reverse('api-hr:position-detail', kwargs={'pk': self.position.pk}), data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Verify the changes were saved to database
        self.position.refresh_from_db()
        self.assertEqual(self.position.title, 'Senior Software Engineer')
        self.assertEqual(self.position.monthly_rate, 6000)

    def test_update_position_put(self):
        """Test updating a position using PUT request"""
        data = {
            'title': 'Lead Software Engineer',
            'department': self.department.id,
            'is_manager': True,
            'is_active': True,
            'job_description': 'Leads development team',
            'monthly_rate': 7000
        }
        response = self.client.put(reverse('api-hr:position-detail', kwargs={'pk': self.position.pk}), data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Verify the changes were saved to database
        self.position.refresh_from_db()
        self.assertEqual(self.position.title, 'Lead Software Engineer')
        self.assertEqual(self.position.is_manager, True)
        self.assertEqual(self.position.job_description, 'Leads development team')
        self.assertEqual(self.position.monthly_rate, 7000)

    def test_delete_position(self):
        """Test deleting a position (DELETE request)"""
        position_pk = self.position.pk
        
        # Verify position exists before deletion
        self.assertTrue(Position.objects.filter(pk=position_pk).exists())
        
        response = self.client.delete(reverse('api-hr:position-detail', kwargs={'pk': position_pk}))
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        
        # Verify position was deleted from database
        self.assertFalse(Position.objects.filter(pk=position_pk).exists())

    def test_create_position_invalid_data(self):
        """Test creating position with invalid data"""
        data = {
            'title': '',  # Required field
            'department': 99999,  # Non-existent department
            'monthly_rate': -1000  # Potentially invalid value
        }
        response = self.client.post(reverse('api-hr:position-list'), data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(Position.objects.filter(title='').exists())

    def test_get_nonexistent_position(self):
        """Test retrieving a non-existent position"""
        response = self.client.get(reverse('api-hr:position-detail', kwargs={'pk': 99999}))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_update_nonexistent_position(self):
        """Test updating a non-existent position"""
        data = {'title': 'Updated Title'}
        response = self.client.patch(reverse('api-hr:position-detail', kwargs={'pk': 99999}), data)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_delete_nonexistent_position(self):
        """Test deleting a non-existent position"""
        response = self.client.delete(reverse('api-hr:position-detail', kwargs={'pk': 99999}))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

