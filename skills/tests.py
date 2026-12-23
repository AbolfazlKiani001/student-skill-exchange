import io
import shutil
import tempfile

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, Client, override_settings
from django.urls import reverse
from PIL import Image

from .models import Skill, Like, Profile, StudentProfile, contactmessage

TEMP_MEDIA = tempfile.mkdtemp()


def make_png(size=(20, 20)):
    buf = io.BytesIO()
    Image.new('RGB', size, 'red').save(buf, 'PNG')
    return buf.getvalue()


@override_settings(MEDIA_ROOT=TEMP_MEDIA)
class SiteTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TEMP_MEDIA, ignore_errors=True)

    def setUp(self):
        self.skill = Skill.objects.create(name='Python', description='d', category='code')
        self.user = User.objects.create_user('ali', password='pass12345', first_name='علی')
        self.other = User.objects.create_user('sara', password='pass12345')

    # ---------- صفحات عمومی ----------
    def test_public_pages_render(self):
        for name in ['skill_list', 'login', 'register', 'about', 'contact']:
            self.assertEqual(self.client.get(reverse(name)).status_code, 200, name)
        self.assertEqual(self.client.get(reverse('skill_detail', args=[self.skill.id])).status_code, 200)

    def test_catalog_stats_and_empty_state(self):
        r = self.client.get(reverse('skill_list'))
        self.assertEqual(r.context['skills_count'], 1)
        Skill.objects.all().delete()
        self.assertContains(self.client.get(reverse('skill_list')), 'هنوز مهارتی ثبت نشده')

    # ---------- لایک ----------
    def test_like_requires_login_and_post(self):
        url = reverse('toggle_like', args=[self.skill.id])
        self.assertEqual(self.client.get(url).status_code, 405)
        self.assertEqual(self.client.post(url).status_code, 403)

    def test_like_toggle_and_unique(self):
        self.client.login(username='ali', password='pass12345')
        url = reverse('toggle_like', args=[self.skill.id])
        self.assertEqual(self.client.post(url).json(), {'liked': True, 'like_count': 1})
        self.assertEqual(self.client.post(url).json(), {'liked': False, 'like_count': 0})
        self.client.post(url)
        Client().login(username='sara', password='pass12345')
        self.assertEqual(Like.objects.count(), 1)

    def test_like_csrf_enforced(self):
        c = Client(enforce_csrf_checks=True)
        c.login(username='ali', password='pass12345')
        self.assertEqual(c.post(reverse('toggle_like', args=[self.skill.id])).status_code, 403)

    # ---------- ورود / خروج ----------
    def test_login_and_next(self):
        r = self.client.post(reverse('login'), {'username': 'ali', 'password': 'pass12345', 'next': '/profile/'})
        self.assertRedirects(r, '/profile/', fetch_redirect_response=False)

    def test_login_blocks_external_next(self):
        r = self.client.post(reverse('login'), {'username': 'ali', 'password': 'pass12345', 'next': 'https://evil.example/'})
        self.assertRedirects(r, reverse('skill_list'), fetch_redirect_response=False)

    def test_login_wrong_password_keeps_username(self):
        r = self.client.post(reverse('login'), {'username': 'ali', 'password': 'bad'})
        self.assertContains(r, 'نام کاربری یا رمز عبور اشتباه است.')
        self.assertContains(r, 'value="ali"')

    def test_logout_is_post_only(self):
        self.client.login(username='ali', password='pass12345')
        self.assertEqual(self.client.get(reverse('logout')).status_code, 405)
        self.client.post(reverse('logout'))
        self.assertNotIn('_auth_user_id', self.client.session)

    # ---------- ثبت‌نام ----------
    def _reg(self, **over):
        data = dict(first_name='نیما', last_name='کریمی', username='nima', student_id='4001',
                    email='n@x.com', major='cs', password='pass12345', confirm_password='pass12345', terms='on')
        data.update(over)
        return self.client.post(reverse('register'), data)

    def test_register_success(self):
        r = self._reg()
        self.assertRedirects(r, reverse('login'), fetch_redirect_response=False)
        self.assertTrue(StudentProfile.objects.filter(student_id='4001', major='cs').exists())

    def test_register_error_keeps_values_but_not_password(self):
        r = self._reg(confirm_password='different')
        self.assertContains(r, 'رمزهای عبور یکسان نیستند.')
        self.assertContains(r, 'value="nima"')
        self.assertNotContains(r, 'pass12345')

    def test_register_duplicates(self):
        self._reg()
        self.assertContains(self._reg(email='o@x.com', student_id='9'), 'این نام کاربری قبلاً ثبت شده است.')
        self.assertContains(self._reg(username='x', student_id='9'), 'این ایمیل قبلاً ثبت شده است.')

    # ---------- پروفایل ----------
    def test_profile_requires_login(self):
        r = self.client.get(reverse('profile'))
        self.assertRedirects(r, '/login/?next=/profile/', fetch_redirect_response=False)

    def test_profile_upload_and_liked_list(self):
        self.client.login(username='ali', password='pass12345')
        Like.objects.create(user=self.user, skill=self.skill)
        r = self.client.post(reverse('profile'), {'image': SimpleUploadedFile('me.png', make_png(), 'image/png')})
        self.assertRedirects(r, reverse('profile'), fetch_redirect_response=False)
        page = self.client.get(reverse('profile'))
        self.assertContains(page, Profile.objects.get(user=self.user).image.url)
        self.assertEqual([s.id for s in page.context['liked_skills']], [self.skill.id])

    def test_profile_rejects_fake_and_large_images(self):
        self.client.login(username='ali', password='pass12345')
        r = self.client.post(reverse('profile'), {'image': SimpleUploadedFile('x.png', b'not image', 'image/png')})
        self.assertEqual(r.status_code, 200)
        big = SimpleUploadedFile('big.png', make_png() + b'0' * (2 * 1024 * 1024 + 10), 'image/png')
        r = self.client.post(reverse('profile'), {'image': big})
        self.assertEqual(r.status_code, 200)
        self.assertFalse(Profile.objects.filter(user=self.user).exclude(image='').exists())

    # ---------- تماس ----------
    def test_contact_success_redirects(self):
        r = self.client.post(reverse('contact'), dict(name='a', email='a@a.com', subject='s', message='m'))
        self.assertRedirects(r, reverse('contact'), fetch_redirect_response=False)
        self.assertEqual(contactmessage.objects.count(), 1)

    def test_contact_missing_field_keeps_data(self):
        r = self.client.post(reverse('contact'), dict(name='a', email='a@a.com', subject='', message='m'))
        self.assertContains(r, 'لطفاً تمام فیلدها را تکمیل کنید.')
        self.assertEqual(contactmessage.objects.count(), 0)

    # ---------- ادمین ----------
    def test_admin_can_upload_skill_image(self):
        User.objects.create_superuser('boss', 'b@b.com', 'pass12345')
        c = Client()
        c.login(username='boss', password='pass12345')
        r = c.post('/admin/skills/skill/add/', {
            'name': 'Django', 'description': 'd', 'category': 'web',
            'image': SimpleUploadedFile('s.png', make_png(), 'image/png'),
        })
        self.assertEqual(r.status_code, 302)
        self.assertTrue(Skill.objects.get(name='Django').image.name.startswith('skills/'))
        for model in ['skill', 'profile', 'like', 'studentprofile', 'contactmessage']:
            self.assertEqual(c.get(f'/admin/skills/{model}/').status_code, 200, model)
