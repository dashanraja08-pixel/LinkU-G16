from django import forms
from .models import Interest, MatchingProfile


class MatchingProfileForm(forms.ModelForm):
    interests = forms.ModelMultipleChoiceField(
        queryset=Interest.objects.all(),
        widget=forms.CheckboxSelectMultiple,
        required=False,
    )

    class Meta:
        model = MatchingProfile
        fields = ["category", "interests", "is_visible"]
        widgets = {
            "category": forms.RadioSelect,
        }

    def clean_interests(self):
        interests = self.cleaned_data["interests"]
        if len(interests) < 1:
            raise forms.ValidationError("Pick at least one interest so we can find good matches.")
        if len(interests) > 8:
            raise forms.ValidationError("Please choose 8 interests or fewer.")
        return interests