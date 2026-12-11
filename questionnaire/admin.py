from django.contrib import admin

from .models import CardTheme, Response


@admin.register(CardTheme)
class CardThemeAdmin(admin.ModelAdmin):
    list_display = ("name", "image_path")
    search_fields = ("name",)


@admin.register(Response)
class ResponseAdmin(admin.ModelAdmin):
    list_display = ("name", "card_theme")
    list_filter = ("card_theme",)
    search_fields = ("name", "message")
