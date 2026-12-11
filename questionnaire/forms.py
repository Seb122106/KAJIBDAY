from django import forms

from .models import CardTheme, Response


class ResponseForm(forms.ModelForm):
    card_theme = forms.ModelChoiceField(
        queryset=CardTheme.objects.none(),
        required=False,
        label="Card theme",
    )

    class Meta:
        model = Response
        fields = ["name", "message", "optional_image", "card_theme"]
        widgets = {
            "message": forms.Textarea(attrs={"rows": 4}),
            "optional_image": forms.ClearableFileInput(attrs={"accept": "image/*"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        themes = CardTheme.objects.all()
        theme_field = self.fields["card_theme"]
        theme_field.queryset = themes
        if themes.exists():
            theme_field.empty_label = "Choose a card theme"
        else:
            theme_field.empty_label = "No card themes available yet"
            theme_field.disabled = True
