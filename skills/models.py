
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import RegexValidator


class Skill(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    category = models.CharField(max_length=100)
    image = models.ImageField(
        upload_to='skills/',
        blank=True,
        null=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.name


class contactmessage(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=100)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'پیام تماس'
        verbose_name_plural = 'پیام‌های تماس'

    def __str__(self):
        return self.subject


class StudentProfile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
    )
    student_id = models.CharField(
        max_length=30,
        unique=True,
    )
    major = models.CharField(max_length=50)

    def __str__(self):
        return self.user.username


class Profile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile',
    )
    image = models.ImageField(
        upload_to='profiles/',
        blank=True,
        null=True,
    )

    def __str__(self):
        return self.user.username


class Like(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='likes',
    )
    skill = models.ForeignKey(
        Skill,
        on_delete=models.CASCADE,
        related_name='likes',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'skill'],
                name='unique_user_skill_like',
            )
        ]
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.username} ♥ {self.skill.name}'


class UserPreferences(models.Model):

    THEME_CHOICES = [
        ('system', 'خودکار'),
        ('light', 'روشن'),
        ('dark', 'تاریک'),
    ]

    FONT_SIZE_CHOICES = [
        ('small', 'کوچک'),
        ('normal', 'معمولی'),
        ('large', 'بزرگ'),
    ]

    FONT_FAMILY_CHOICES = [
        ('site', 'استفاده از فونت پیش‌فرض سایت'),
        ('vazirmatn', 'وزیرمتن'),
        ('shabnam', 'شبنم'),
        ('sahel', 'ساحل'),
        ('samim', 'صمیم'),
        ('estedad', 'استعداد'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='preferences',
    )

    theme = models.CharField(
        max_length=10,
        choices=THEME_CHOICES,
        default='system',
    )

    font_size = models.CharField(
        max_length=10,
        choices=FONT_SIZE_CHOICES,
        default='normal',
    )

    font_family = models.CharField(
        max_length=20,
        choices=FONT_FAMILY_CHOICES,
        default='site',
        verbose_name='فونت دلخواه',
    )

    primary_color = models.CharField(
        max_length=7,
        default='#0f766e',
        validators=[
            RegexValidator(
                regex=r'^#[0-9A-Fa-f]{6}$',
                message='رنگ معتبر نیست.',
            )
        ],
    )

    def __str__(self):
        return f'تنظیمات {self.user.username}'


class SiteSettings(models.Model):

    THEME_CHOICES = [
        ('system', 'خودکار'),
        ('light', 'روشن'),
        ('dark', 'تاریک'),
    ]

    FONT_FAMILY_CHOICES = [
        ('vazirmatn', 'وزیرمتن'),
        ('shabnam', 'شبنم'),
        ('sahel', 'ساحل'),
        ('samim', 'صمیم'),
        ('estedad', 'استعداد'),
    ]

    site_name = models.CharField(
        max_length=100,
        default='تبادل مهارت',
    )

    tagline = models.CharField(
        max_length=200,
        blank=True,
        default='سامانه تبادل مهارت دانشجویان',
    )

    logo = models.ImageField(
        upload_to='site/',
        blank=True,
        null=True,
    )

    favicon = models.ImageField(
        upload_to='site/',
        blank=True,
        null=True,
    )

    primary_color = models.CharField(
        max_length=7,
        default='#0f766e',
        validators=[
            RegexValidator(
                regex=r'^#[0-9A-Fa-f]{6}$',
                message='رنگ باید با فرمت HEX مانند #0f766e باشد.',
            )
        ],
    )

    theme = models.CharField(
        max_length=10,
        choices=THEME_CHOICES,
        default='system',
    )

    font_family = models.CharField(
        max_length=20,
        choices=FONT_FAMILY_CHOICES,
        default='vazirmatn',
        verbose_name='فونت قالب سایت',
    )

    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        settings, created = cls.objects.get_or_create(pk=1)
        return settings

    def __str__(self):
        return self.site_name
