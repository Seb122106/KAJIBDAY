from django.db import models


class CardTheme(models.Model):
    name = models.CharField("Name", max_length=80, unique=True)
    image_path = models.CharField("Background image", max_length=100, blank=True, default="")

    class Meta:
        ordering = ["name"]
        verbose_name = "Card theme"
        verbose_name_plural = "Card Themes"

    def __str__(self):
        return self.name


class Response(models.Model):
    name = models.CharField("Name", max_length=100)
    message = models.TextField("Message", max_length=300)
    optional_image = models.ImageField(
        "Optional image",
        upload_to="responses/",
        blank=True,
    )
    card_theme = models.ForeignKey(
        CardTheme,
        on_delete=models.SET_NULL,
        related_name="responses",
        verbose_name="Card theme",
        blank=True,
        null=True,
    )

    class Meta:
        db_table = "Responses"
        ordering = ["-pk"]

    def __str__(self):
        return self.name
