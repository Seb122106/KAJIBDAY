from io import BytesIO
from tempfile import TemporaryDirectory

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.test import override_settings
from PIL import Image

from questionnaire.models import CardTheme, Response


class MasterResponseGalleryTests(TestCase):
    def setUp(self):
        from django.contrib.auth import get_user_model

        self.admin = get_user_model().objects.create_user(
            username="admin",
            password="test-password",
            is_staff=True,
        )
        self.client.force_login(self.admin)

    def test_staff_sees_each_response_as_a_card(self):
        Response.objects.create(
            name="Mina",
            message="Hello from the valley.",
        )

        response = self.client.get("/master/")

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "master/home.html")
        self.assertContains(response, "class=\"response-card\"")
        self.assertContains(response, "Mina")
        self.assertContains(response, "Hello from the valley.")
        self.assertNotContains(response, "No image attached")

    def test_staff_sees_response_image_in_its_card(self):
        image_buffer = BytesIO()
        Image.new("RGB", (2, 2), color="green").save(image_buffer, format="PNG")

        with TemporaryDirectory() as media_root, override_settings(MEDIA_ROOT=media_root):
            Response.objects.create(
                name="Mina",
                message="Garden picture.",
                optional_image=SimpleUploadedFile(
                    "garden.png",
                    image_buffer.getvalue(),
                    content_type="image/png",
                ),
            )

            response = self.client.get("/master/")

            self.assertContains(response, "/media/responses/garden.png")
            self.assertContains(response, "Image shared by Mina")

    def test_selected_theme_image_is_used_as_card_background(self):
        theme = CardTheme.objects.get(name="Minecraft Theme")
        Response.objects.create(
            name="Mina",
            message="A themed response.",
            card_theme=theme,
        )

        response = self.client.get("/master/")

        self.assertContains(response, "response-card--themed")
        self.assertContains(response, "/static/CardThemeMC.png")
