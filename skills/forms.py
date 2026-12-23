from django import forms
from .models import Profile

MAX_IMAGE_SIZE = 2 * 1024 * 1024  # 2MB


class ProfileImageForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['image']
        widgets = {
            'image': forms.FileInput(attrs={'accept': 'image/*'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['image'].required = True

    def clean_image(self):
        image = self.cleaned_data['image']
        if image.size > MAX_IMAGE_SIZE:
            raise forms.ValidationError('حجم عکس نباید بیشتر از ۲ مگابایت باشد.')
        return image
