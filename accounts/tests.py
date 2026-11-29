from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from .models import StudentProfile

class AccountAuthTests(TestCase):
    def setUp(self):
        self.register_url = reverse('register')
        self.login_url = reverse('login')
        self.logout_url = reverse('logout')
        self.dashboard_url = reverse('dashboard')

        self.valid_data = {
            'username': 'sofea_test',
            'first_name': 'Sofea',
            'last_name': 'Aliya',
            'email': 'sofea@student.edu.my',
            'student_id': '1221104567',
            'faculty': 'FCI',
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!',
        }

    def test_student_registration_creates_user_and_profile(self):
        response = self.client.post(self.register_url, data=self.valid_data)
        self.assertRedirects(response, self.dashboard_url)
        self.assertTrue(User.objects.filter(username='sofea_test').exists())
        self.assertTrue(StudentProfile.objects.filter(student_id='1221104567').exists())

    def test_duplicate_student_id_is_blocked(self):
        self.client.post(self.register_url, data=self.valid_data)
        self.client.post(self.logout_url)

        duplicate_data = self.valid_data.copy()
        duplicate_data['username'] = 'different_user'
        duplicate_data['email'] = 'other@student.edu.my'

        response = self.client.post(self.register_url, data=duplicate_data)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'This Student ID is already registered.')

    def test_dashboard_requires_login(self):
        response = self.client.get(self.dashboard_url)
        self.assertRedirects(response, f"{self.login_url}?next={self.dashboard_url}")

    def test_login_and_logout_flow(self):
        self.client.post(self.register_url, data=self.valid_data)
        self.client.post(self.logout_url)

        login_response = self.client.post(self.login_url, {
            'username': 'sofea_test',
            'password': 'StrongPass123!'
        })
        self.assertRedirects(login_response, self.dashboard_url)
