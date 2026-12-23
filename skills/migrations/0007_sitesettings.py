from django.db import migrations, models
import django.core.validators


class Migration(migrations.Migration):

    dependencies = [
        ('skills', '0006_skill_image_profile'),
    ]

    operations = [
        migrations.CreateModel(
            name='SiteSettings',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('site_name', models.CharField(default='تبادل مهارت دانشجویان', max_length=100)),
                ('logo', models.ImageField(blank=True, null=True, upload_to='site/')),
                ('favicon', models.ImageField(blank=True, null=True, upload_to='site/')),
                ('primary_color', models.CharField(default='#0f766e', max_length=7, validators=[django.core.validators.RegexValidator(r'^#[0-9A-Fa-f]{6}$', 'رنگ باید با قالب #RRGGBB وارد شود.')])) ,
                ('font_family', models.CharField(choices=[('Vazirmatn', 'وزیرمتن'), ('Tahoma', 'Tahoma'), ('Arial', 'Arial'), ('system-ui', 'فونت پیش‌فرض سیستم')], default='Vazirmatn', max_length=30)),
            ],
            options={'verbose_name': 'تنظیمات سایت', 'verbose_name_plural': 'تنظیمات سایت'},
        ),
    ]
