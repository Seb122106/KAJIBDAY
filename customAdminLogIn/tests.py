from django.test import TestCase


class AdminLoginTests(TestCase):
    def setUp(self):
        from django.contrib.auth import get_user_model

        user_model = get_user_model()
        self.admin = user_model.objects.create_user(
            username='admin',
            password='test-password',
            is_staff=True,
        )
        self.regular_user = user_model.objects.create_user(
            username='visitor',
            password='test-password',
        )

    def test_public_landing_page_is_login(self):
        response = self.client.get('/')

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'customAdminLogIn/login.html')

    def test_authenticated_staff_landing_page_is_still_login(self):
        self.client.force_login(self.admin)

        response = self.client.get('/')

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'customAdminLogIn/login.html')

    def test_questionnaire_is_available_at_its_route(self):
        response = self.client.get('/questionnaire/')

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'questionnaire/questionnaire.html')

    def test_login_links_to_public_questionnaire(self):
        response = self.client.get('/login/')

        self.assertContains(response, 'GO TO QUESTIONNAIRE')
        self.assertContains(response, 'href="/questionnaire/"')

    def test_staff_user_is_logged_in_and_redirected_to_master(self):
        response = self.client.post(
            '/login/',
            {'username': 'admin', 'password': 'test-password'},
        )

        self.assertRedirects(response, '/master/')
        self.assertTrue(response.wsgi_request.user.is_authenticated)
        self.assertTrue(response.wsgi_request.user.is_staff)

    def test_non_staff_user_cannot_sign_in_as_admin(self):
        response = self.client.post(
            '/login/',
            {'username': 'visitor', 'password': 'test-password'},
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.wsgi_request.user.is_authenticated)
        self.assertContains(response, 'does not have admin access')

    def test_master_page_requires_staff_login(self):
        response = self.client.get('/master/')

        self.assertRedirects(response, '/login/?next=/master/')

    def test_master_page_rejects_authenticated_non_staff_user(self):
        self.client.force_login(self.regular_user)

        response = self.client.get('/master/')

        self.assertRedirects(response, '/login/')
