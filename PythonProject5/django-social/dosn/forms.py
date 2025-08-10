from django import forms
from .models import DoNews
from django.contrib.auth.forms import UserCreationForm

class DoNewsForm(forms.ModelForm):
    body = forms.CharField(
        required=True,
    widget=forms.Textarea(attrs={"placeholder": "ДО новость об...",
                                 "class": "textarea is-success is-medium"}),
    label="")

    class Meta:
        model = DoNews
        fields = ['body']
        exclude = ("user",)

class CustomUserCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        fields = UserCreationForm.Meta.fields + ("email",)