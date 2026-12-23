from django.shortcuts import render, redirect, get_object_or_404
from django.template.loader import render_to_string
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.models import User
from order.models import Comment
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Q
from django.http import JsonResponse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_GET, require_POST
from .models import Skill, contactmessage, StudentProfile, Like, Profile
from .forms import ProfileImageForm


# رشته‌های تحصیلی: یک منبع واحد برای فرم ثبت‌نام و صفحه پروفایل
MAJORS = [
    ('cs', 'مهندسی کامپیوتر'),
    ('it', 'فناوری اطلاعات'),
    ('ee', 'مهندسی برق'),
    ('math', 'ریاضی'),
    ('other', 'سایر'),
]
MAJOR_LABELS = dict(MAJORS)


def _liked_skill_ids(request):
    """مجموعه‌ی id مهارت‌هایی که کاربر فعلی لایک کرده است."""
    if not request.user.is_authenticated:
        return set()
    return set(
        Like.objects.filter(user=request.user).values_list('skill_id', flat=True)
    )


def skill_list(request):
    skills = list(Skill.objects.annotate(like_count=Count('likes')))
    liked_ids = _liked_skill_ids(request)
    for skill in skills:
        skill.liked = skill.id in liked_ids

    return render(request, 'skills/skill_list.html', {
        'skills': skills,
        'skills_count': len(skills),
        'categories_count': len({skill.category for skill in skills}),
        'my_likes_count': len(liked_ids),
    })


@require_GET
def skill_search(request):
    query = request.GET.get('q', '').strip()

    skills_query = Skill.objects.annotate(like_count=Count('likes'))
    if query:
        skills_query = skills_query.filter(
            Q(name__icontains=query)
            | Q(description__icontains=query)
            | Q(category__icontains=query)
        )

    skills = list(skills_query.order_by('-created_at'))
    liked_ids = _liked_skill_ids(request)
    for skill in skills:
        skill.liked = skill.id in liked_ids

    html = render_to_string(
        'skills/_skill_search_results.html',
        {'skills': skills, 'query': query},
        request=request,
    )
    return JsonResponse({'html': html, 'count': len(skills)})


def skill_detail(request, skill_id):
    skill = get_object_or_404(
        Skill.objects.annotate(like_count=Count('likes')),
        id=skill_id
    )

    comments = Comment.objects.filter(
        skill=skill
    ).select_related('user').order_by('-created_at')

    return render(request, 'skills/skill_detail.html', {
        'skill': skill,
        'liked': skill.id in _liked_skill_ids(request),
        'comments': comments,
    })

@require_POST
def toggle_like(request, pk):
    if not request.user.is_authenticated:
        return JsonResponse(
            {'error': 'برای لایک کردن باید وارد شوید.'},
            status=403
        )

    skill = get_object_or_404(Skill, pk=pk)

    # get_or_create + UniqueConstraint: حتی با دو کلیک همزمان، رکورد تکراری ساخته نمی‌شود
    like, created = Like.objects.get_or_create(user=request.user, skill=skill)
    if not created:
        like.delete()

    return JsonResponse({
        'liked': created,
        'like_count': skill.likes.count(),
    })

def _safe_next(request):
    """آدرس next را فقط در صورت امن بودن (همین سایت) قبول می‌کند."""
    target = request.POST.get('next') or request.GET.get('next') or ''
    if target and url_has_allowed_host_and_scheme(
        target, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        return target
    return ''


def login(request):
    if request.user.is_authenticated:
        return redirect('skill_list')

    next_url = _safe_next(request)

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            auth_login(request, user)
            return redirect(next_url or 'skill_list')

        return render(request, 'skills/login.html', {
            'error': 'نام کاربری یا رمز عبور اشتباه است.',
            'username': username,
            'next': next_url,
        })

    return render(request, 'skills/login.html', {'next': next_url})


@require_POST
def logout(request):
    auth_logout(request)
    messages.info(request, 'از حساب کاربری خارج شدید.')
    return redirect('skill_list')


def _register_ctx(request):
    """مقادیر قبلی فرم (به‌جز رمز عبور) و لیست رشته‌ها برای نمایش دوباره‌ی فرم."""
    data = request.POST.copy() if request.method == 'POST' else {}
    if hasattr(data, 'pop'):
        data.pop('password', None)
        data.pop('confirm_password', None)
    return {'form_data': data, 'majors': MAJORS}


def register(request):
    if request.method == 'POST':
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        username = request.POST.get('username', '').strip()
        student_id = request.POST.get('student_id', '').strip()
        email = request.POST.get('email', '').strip()
        major = request.POST.get('major', '')
        password = request.POST.get('password', '')
        confirm_password = request.POST.get('confirm_password', '')
        terms = request.POST.get('terms')

        if not all([first_name, last_name, username, student_id,
                    email, major, password, confirm_password]):
            return render(request, 'skills/register.html', {
                **_register_ctx(request),
                'error': 'تمام فیلدها را تکمیل کنید.'
            })

        if not terms:
            return render(request, 'skills/register.html', {
                **_register_ctx(request),
                'error': 'باید قوانین سامانه را بپذیرید.'
            })

        if password != confirm_password:
            return render(request, 'skills/register.html', {
                **_register_ctx(request),
                'error': 'رمزهای عبور یکسان نیستند.'
            })

        if len(password) < 8:
            return render(request, 'skills/register.html', {
                **_register_ctx(request),
                'error': 'رمز عبور باید حداقل ۸ کاراکتر باشد.'
            })

        if User.objects.filter(username=username).exists():
            return render(request, 'skills/register.html', {
                **_register_ctx(request),
                'error': 'این نام کاربری قبلاً ثبت شده است.'
            })

        if User.objects.filter(email=email).exists():
            return render(request, 'skills/register.html', {
                **_register_ctx(request),
                'error': 'این ایمیل قبلاً ثبت شده است.'
            })

        if User.objects.filter(studentprofile__student_id=student_id).exists():
            return render(request, 'skills/register.html', {
                **_register_ctx(request),
                'error': 'این شماره دانشجویی قبلاً ثبت شده است.'
            })

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name
        )

        StudentProfile.objects.create(
            user=user,
            student_id=student_id,
            major=major
        )

        messages.success(request, 'ثبت‌نام با موفقیت انجام شد. اکنون وارد شوید.')
        return redirect('login')

    return render(request, 'skills/register.html', _register_ctx(request))


@login_required(login_url='login')
def profile(request):
    user_profile, _ = Profile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        form = ProfileImageForm(request.POST, request.FILES, instance=user_profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'عکس پروفایل با موفقیت ذخیره شد.')
            return redirect('profile')
    else:
        form = ProfileImageForm(instance=user_profile)

    student = StudentProfile.objects.filter(user=request.user).first()

    liked_ids = _liked_skill_ids(request)
    liked_skills = list(
        Skill.objects.filter(id__in=liked_ids).annotate(like_count=Count('likes'))
    )
    for skill in liked_skills:
        skill.liked = True

    return render(request, 'skills/profile.html', {
        'profile': user_profile,
        'form': form,
        'student': student,
        'major_label': MAJOR_LABELS.get(student.major, student.major) if student else '',
        'liked_skills': liked_skills,
    })


def about(request):
    return render(request, 'skills/about.html')

def contact(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        subject = request.POST.get('subject', '').strip()
        message = request.POST.get('message', '').strip()

        if name and email and subject and message:
            contactmessage.objects.create(
                name=name,
                email=email,
                subject=subject,
                message=message
            )

            messages.success(request, 'پیام شما با موفقیت ثبت شد.')
            return redirect('contact')

        return render(request, 'skills/contact.html', {
            'error': 'لطفاً تمام فیلدها را تکمیل کنید.',
            'form_data': request.POST,
        })

    return render(request, 'skills/contact.html')
# Create your views here.
