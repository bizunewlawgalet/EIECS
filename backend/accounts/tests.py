from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model


class RegistrationRolePickerTests(TestCase):
    def test_registration_defaults_to_account_type_picker(self):
        response = self.client.get(reverse('register'))

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['show_role_picker'])
        self.assertContains(response, 'Choose your account type to continue')
        self.assertContains(response, 'MoLS Regulator')

    def test_selected_role_opens_its_existing_registration_form(self):
        for role in ('seeker', 'agency'):
            with self.subTest(role=role):
                response = self.client.get(reverse('register'), {'role': role})

                self.assertEqual(response.status_code, 200)
                self.assertFalse(response.context['show_role_picker'])
                self.assertEqual(response.context['active_tab'], role)
                self.assertContains(response, 'id="registrationTab"')


class DashboardNavigationTests(TestCase):
    def test_signed_in_regulator_sees_dashboard_sidebar_and_logout(self):
        user = get_user_model().objects.create_user(
            username='mols_admin',
            password='Admin@1234',
            role='ADMIN',
        )
        self.client.force_login(user)

        response = self.client.get(reverse('dashboard'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'aria-label="EIECS dashboard navigation"')
        self.assertContains(response, 'href="/dashboard/#license-vetting"')
        self.assertContains(response, 'href="/dashboard/#grievances"')
        self.assertContains(response, 'dashboard-sidebar-logout')

    def test_anonymous_dashboard_does_not_show_signed_in_sidebar(self):
        response = self.client.get(reverse('dashboard'))

        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, 'aria-label="EIECS dashboard navigation"')

    def test_agency_and_job_seeker_dashboards_have_role_specific_navigation(self):
        User = get_user_model()
        dashboards = (
            ('AGENCY', 'agencies', 'Recruitment Pipeline'),
            ('JOB_SEEKER', 'jobs', 'My Applications'),
        )

        for role, route, menu_item in dashboards:
            with self.subTest(role=role):
                user = User.objects.create_user(
                    username=f'{role.lower()}_user',
                    password='TestPass123!',
                    role=role,
                )
                self.client.force_login(user)

                response = self.client.get(reverse(route))

                self.assertEqual(response.status_code, 200)
                self.assertContains(response, 'aria-label="EIECS dashboard navigation"')
                self.assertContains(response, menu_item)
                self.assertContains(response, 'dashboard-sidebar-logout')

                profile_response = self.client.get(reverse('profile'))

                self.assertEqual(profile_response.status_code, 200)
                self.assertContains(profile_response, 'aria-label="EIECS dashboard navigation"')


class PasswordVisibilityToggleTests(TestCase):
    def test_login_password_field_has_visibility_toggle(self):
        response = self.client.get(reverse('login'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'class="password-toggle"', count=1)

    def test_registration_password_fields_have_visibility_toggles(self):
        for role in ('seeker', 'agency'):
            with self.subTest(role=role):
                response = self.client.get(reverse('register'), {'role': role})

                self.assertEqual(response.status_code, 200)
                self.assertContains(response, 'class="password-toggle"', count=4)
