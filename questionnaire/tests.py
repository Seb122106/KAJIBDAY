from io import BytesIO
from tempfile import TemporaryDirectory

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from .models import CardTheme, Response


class QuestionnaireResponseTests(TestCase):
    def setUp(self):
        self.questionnaire_url = reverse("questionnaire_home")

    def test_public_can_submit_response_without_image(self):
        response = self.client.post(
            self.questionnaire_url,
            {"name": "Mina", "message": "Hello from the valley!"},
        )

        self.assertRedirects(response, self.questionnaire_url)
        response_page = self.client.get(self.questionnaire_url)
        self.assertEqual(response_page.status_code, 200)
        self.assertContains(response_page, "Card theme")
        saved_response = Response.objects.get(name="Mina")
        self.assertEqual(saved_response.message, "Hello from the valley!")

    def test_message_at_300_character_limit_is_accepted(self):
        message = "x" * 300

        response = self.client.post(
            self.questionnaire_url,
            {"name": "Mina", "message": message},
        )

        self.assertRedirects(response, self.questionnaire_url)
        self.assertEqual(Response.objects.get(name="Mina").message, message)

    def test_message_over_300_characters_is_rejected(self):
        response = self.client.post(
            self.questionnaire_url,
            {"name": "Mina", "message": "x" * 301},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Ensure this value has at most 300 characters")
        self.assertFalse(Response.objects.filter(name="Mina").exists())

    def test_public_can_submit_response_with_image(self):
        image_buffer = BytesIO()
        Image.new("RGB", (2, 2), color="green").save(image_buffer, format="PNG")
        image = SimpleUploadedFile(
            "garden.png",
            image_buffer.getvalue(),
            content_type="image/png",
        )

        with TemporaryDirectory() as media_root, override_settings(MEDIA_ROOT=media_root):
            response = self.client.post(
                self.questionnaire_url,
                {
                    "name": "Mina",
                    "message": "A picture from my garden.",
                    "optional_image": image,
                },
            )

            self.assertRedirects(response, self.questionnaire_url)
            saved_response = Response.objects.get(name="Mina")
            self.assertEqual(saved_response.optional_image.name, "responses/garden.png")
            self.assertTrue(
                saved_response.optional_image.storage.exists(saved_response.optional_image.name)
            )

    def test_invalid_image_is_rejected(self):
        image = SimpleUploadedFile(
            "not-an-image.png",
            b"not an image",
            content_type="image/png",
        )

        response = self.client.post(
            self.questionnaire_url,
            {
                "name": "Mina",
                "message": "Invalid upload test.",
                "optional_image": image,
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Upload a valid image.")

    def test_theme_selector_offers_all_card_themes(self):
        response = self.client.get(self.questionnaire_url)

        self.assertContains(response, "Card theme")
        theme_choices = {
            theme.name: theme.image_path
            for theme in response.context["form"].fields["card_theme"].queryset
        }
        self.assertCountEqual(
            theme_choices.items(),
            [
                ("Minecraft Theme", "CardThemeMC.png"),
                ("Project Zomboid Theme", "CardThemePJZ.png"),
                ("SouthPark Theme", "CardThemeSP.png"),
                ("Valorant Theme", "CardThemeValo.png"),
            ],
        )
        self.assertFalse(response.context["form"].fields["card_theme"].disabled)

    def test_response_saves_selected_card_theme(self):
        theme = CardTheme.objects.create(name="Forest")

        response = self.client.post(
            self.questionnaire_url,
            {
                "name": "Mina",
                "message": "A themed card.",
                "card_theme": str(theme.pk),
            },
        )

        self.assertRedirects(response, self.questionnaire_url)
        saved_response = Response.objects.get(name="Mina")
        self.assertEqual(saved_response.card_theme, theme)
