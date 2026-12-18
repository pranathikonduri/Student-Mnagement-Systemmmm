from django.contrib import admin
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import Client, TestCase
from django.urls import reverse

from .forms import AdminUserCreationForm, StudentForm
from .models import Student


class StudentManagementTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username='test-manager',
            email='manager@example.com',
            password='V3ryStrong!DjangoOne9',
        )
        self.student = Student.objects.create(
            student_name='Alex Johnson',
            roll_number='CS-100',
            email='alex@example.com',
            department='Computer Science',
            year=2,
            course='BSc',
            phone_number='9876543210',
        )

    def test_home_redirects_to_dashboard(self):
        response = self.client.get('/')
        self.assertRedirects(response, reverse('dashboard'), fetch_redirect_response=False)

    def student_data(self, **overrides):
        data = {
            'student_name': 'Priya Rao',
            'roll_number': 'IT-200',
            'email': 'priya@example.com',
            'department': 'Information Technology',
            'year': 3,
            'course': 'BCA',
            'phone_number': '8765432109',
        }
        data.update(overrides)
        return data

    def test_student_pages_require_authentication(self):
        paths = (
            reverse('dashboard'),
            reverse('student_create'),
            reverse('student_detail', args=(self.student.pk,)),
            reverse('student_update', args=(self.student.pk,)),
            reverse('student_delete', args=(self.student.pk,)),
        )
        for path in paths:
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 302)
                self.assertTrue(response.url.startswith(reverse('login')))

        response = self.client.post(
            reverse('student_delete', args=(self.student.pk,))
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Student.objects.filter(pk=self.student.pk).exists())

    def test_login_rejects_bad_credentials_and_logout_uses_post(self):
        response = self.client.post(
            reverse('login'),
            {'username': self.user.username, 'password': 'wrong-password'},
        )
        self.assertContains(response, 'correct username and password')

        response = self.client.post(
            reverse('login'),
            {'username': self.user.username, 'password': 'V3ryStrong!DjangoOne9'},
        )
        self.assertRedirects(response, reverse('dashboard'))

        response = self.client.get(reverse('logout'))
        self.assertEqual(response.status_code, 405)
        response = self.client.post(reverse('logout'))
        self.assertRedirects(response, reverse('login'))

    def test_create_validates_phone_and_duplicate_roll_number(self):
        self.client.force_login(self.user)
        create_url = reverse('student_create')

        response = self.client.post(
            create_url,
            self.student_data(phone_number='98765abc10'),
        )
        self.assertContains(response, 'valid 10-digit Indian mobile number')
        self.assertEqual(Student.objects.count(), 1)

        response = self.client.post(
            create_url,
            self.student_data(roll_number=self.student.roll_number),
        )
        self.assertContains(
            response,
            'Student with this Roll number already exists.',
        )
        self.assertEqual(Student.objects.count(), 1)

        response = self.client.post(
            create_url,
            self.student_data(),
            follow=True,
        )
        self.assertContains(response, 'Priya Rao was registered successfully.')
        self.assertTrue(Student.objects.filter(roll_number='IT-200').exists())

    def test_phone_number_validation_at_form_and_model_levels(self):
        invalid_numbers = (
            '1234567890',
            '0123456789',
            '987654321',
            '98765432101',
            '98765abc10',
            ' 9876543210',
            '9876543210 ',
        )
        for phone_number in invalid_numbers:
            with self.subTest(phone_number=phone_number):
                form = StudentForm(data=self.student_data(phone_number=phone_number))
                self.assertFalse(form.is_valid())
                self.assertIn('phone_number', form.errors)

        invalid_student = Student(
            **self.student_data(
                roll_number='MODEL-INVALID',
                phone_number='98765abc10',
            )
        )
        with self.assertRaises(ValidationError):
            invalid_student.full_clean()

    def test_database_unique_constraint_blocks_duplicate_roll_number(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Student.objects.create(
                    student_name='Duplicate Roll',
                    roll_number=self.student.roll_number,
                    email='duplicate@example.com',
                    department='IT',
                    year=1,
                    course='BCA',
                    phone_number='8765432109',
                )

    def test_dashboard_searches_name_and_roll_number(self):
        second_student = Student.objects.create(
            student_name='Priya Rao',
            roll_number='IT-200',
            email='priya@example.com',
            department='Information Technology',
            year=3,
            course='BCA',
            phone_number='8765432109',
        )
        self.client.force_login(self.user)

        name_response = self.client.get(reverse('dashboard'), {'q': 'aLeX'})
        self.assertEqual(
            list(name_response.context['students']),
            [self.student],
        )
        self.assertEqual(name_response.context['total_students'], 2)
        self.assertContains(name_response, 'student-actions')
        self.assertContains(name_response, 'Details')
        self.assertContains(name_response, 'Edit')
        self.assertContains(name_response, 'Delete')

        roll_response = self.client.get(
            reverse('dashboard'),
            {'q': second_student.roll_number.lower()},
        )
        self.assertEqual(
            list(roll_response.context['students']),
            [second_student],
        )
        no_match_response = self.client.get(
            reverse('dashboard'),
            {'q': 'no-such-student'},
        )
        self.assertEqual(no_match_response.context['students'].count(), 0)
        self.assertContains(no_match_response, 'No students match')

    def test_student_detail_displays_record_fields(self):
        self.client.force_login(self.user)
        response = self.client.get(
            reverse('student_detail', args=(self.student.pk,))
        )
        self.assertContains(response, self.student.email)
        self.assertContains(response, self.student.phone_number)

    def test_update_preserves_record_when_phone_is_invalid(self):
        self.client.force_login(self.user)
        update_url = reverse('student_update', args=(self.student.pk,))
        response = self.client.post(
            update_url,
            self.student_data(
                student_name='Updated Name',
                roll_number=self.student.roll_number,
                phone_number='98765abc10',
            ),
        )
        self.assertContains(response, 'valid 10-digit Indian mobile number')
        self.student.refresh_from_db()
        self.assertEqual(self.student.student_name, 'Alex Johnson')

        response = self.client.post(
            update_url,
            self.student_data(
                student_name='Updated Name',
                roll_number=self.student.roll_number,
            ),
        )
        self.assertRedirects(response, reverse('dashboard'))
        self.student.refresh_from_db()
        self.assertEqual(self.student.student_name, 'Updated Name')

    def test_delete_requires_confirmation_and_csrf_protected_post(self):
        self.client.force_login(self.user)
        delete_url = reverse('student_delete', args=(self.student.pk,))
        confirmation = self.client.get(delete_url)
        self.assertContains(confirmation, 'Delete student?')
        self.assertTrue(Student.objects.filter(pk=self.student.pk).exists())

        csrf_client = Client(enforce_csrf_checks=True)
        csrf_client.force_login(self.user)
        csrf_client.get(delete_url)
        self.assertEqual(csrf_client.post(delete_url).status_code, 403)
        token = csrf_client.cookies['csrftoken'].value
        response = csrf_client.post(
            delete_url,
            {'csrfmiddlewaretoken': token},
            follow=True,
        )
        self.assertContains(response, 'Alex Johnson was deleted successfully.')
        self.assertFalse(Student.objects.filter(pk=self.student.pk).exists())

    def test_student_is_registered_in_admin_with_required_email_form(self):
        self.assertTrue(admin.site.is_registered(Student))
        self.assertIs(
            admin.site._registry[get_user_model()].add_form,
            AdminUserCreationForm,
        )

    def test_admin_user_form_requires_email_and_hashes_password(self):
        password = 'V3ryStrong!DjangoOne9'
        form_data = {
            'username': 'admin-form-test',
            'email': 'newuser@example.com',
            'password1': password,
            'password2': password,
        }
        form = AdminUserCreationForm(data=form_data)
        self.assertTrue(form.is_valid(), form.errors)
        new_user = form.save(commit=False)
        self.assertNotEqual(new_user.password, password)
        self.assertTrue(new_user.check_password(password))

        missing_email = AdminUserCreationForm(
            data={**form_data, 'username': 'admin-form-no-email', 'email': ''}
        )
        self.assertFalse(missing_email.is_valid())
        self.assertIn('email', missing_email.errors)
