
from django import forms
from .models import Profile, UserPreferences

MAX_IMAGE_SIZE = 2 * 1024 * 1024


class ProfileImageForm(forms.ModelForm):

    class Meta:
        model = Profile
        fields = ['image']
        widgets = {
            'image': forms.FileInput(
                attrs={'accept': 'image/jpeg,image/png'}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['image'].required = True

    def clean_image(self):
        image = self.cleaned_data.get('image')

        if image and image.size > MAX_IMAGE_SIZE:
            raise forms.ValidationError(
                'حجم عکس نباید بیشتر از ۲ مگابایت باشد.'
            )

        if image:
            content_type = getattr(image, 'content_type', '')
            if content_type not in ('image/jpeg', 'image/png'):
                raise forms.ValidationError(
                    'فقط تصاویر JPG و PNG مجاز هستند.'
                )

        return image


class UserPreferencesForm(forms.ModelForm):

    class Meta:
        model = UserPreferences
        fields = [
            'theme',
            'font_size',
            'font_family',
            'primary_color',
        ]

        widgets = {
            'theme': forms.Select(),
            'font_size': forms.Select(),
            'font_family': forms.Select(),
            'primary_color': forms.TextInput(
                attrs={
                    'type': 'color',
                    'class': 'color-picker',
                }
            ),
        }

        labels = {
            'theme': 'پوسته سایت',
            'font_size': 'اندازه نوشته‌ها',
            'font_family': 'نوع فونت',
            'primary_color': 'رنگ اصلی سایت',
        }
