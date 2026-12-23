
from django.shortcuts import render, redirect, get_object_or_404
from django.template.loader import render_to_string
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction, IntegrityError
from django.db.models import Count, Q
from django.http import JsonResponse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_GET, require_POST

from order.models import Comment, Cart

from .models import (
    Skill,
    contactmessage,
    StudentProfile,
    Like,
    Profile,
    UserPreferences,
)

from .forms import ProfileImageForm, UserPreferencesForm


MAJORS = [
    ('cs', 'مهندسی کامپیوتر'),
    ('it', 'فناوری اطلاعات'),
    ('ee', 'مهندسی برق'),
    ('math', 'ریاضی'),
    ('other', 'سایر'),
]

MAJOR_LABELS = dict(MAJORS)


def _liked_skill_ids(request):
    if not request.user.is_authenticated:
        return set()

    return set(
        Like.objects.filter(
            user=request.user
        ).values_list('skill_id', flat=True)
    )


def skill_list(request):
    skills = list(
        Skill.objects.annotate(
            like_count=Count('likes', distinct=True)
        ).order_by('-created_at')
    )

    liked_ids = _liked_skill_ids(request)

    for skill in skills:
        skill.liked = skill.id in liked_ids

    return render(request, 'skills/skill_list.html', {
        'skills': skills,
        'skills_count': len(skills),
        'categories_count': len({
            skill.category for skill in skills
        }),
        'my_likes_count': len(liked_ids),
    })


@require_GET
def skill_search(request):
    query = request.GET.get('q', '').strip()

    skills_query = Skill.objects.annotate(
        like_count=Count('likes', distinct=True)
    )

    if query:
        skills_query = skills_query.filter(
            Q(name__icontains=query)
            | Q(description__icontains=query)
            | Q(category__icontains=query)
        )

    skills = list(
        skills_query.order_by('-created_at')
    )

    liked_ids = _liked_skill_ids(request)

    for skill in skills:
        skill.liked = skill.id in liked_ids

    html = render_to_string(
        'skills/_skill_search_results.html',
        {
            'skills': skills,
            'query': query,
        },
        request=request,
    )

    return JsonResponse({
        'html': html,
        'count': len(skills),
    })


def skill_detail(request, skill_id):
    skill = get_object_or_404(
        Skill.objects.annotate(
            like_count=Count('likes', distinct=True)
        ),
        id=skill_id,
    )

    comments = Comment.objects.filter(
        skill=skill
    ).select_related(
        'user'
    ).order_by('-created_at')

    liked = False
    in_cart = False

    if request.user.is_authenticated:
        liked = Like.objects.filter(
            user=request.user,
            skill=skill,
        ).exists()

        in_cart = Cart.objects.filter(
            user=request.user,
            skill=skill,
        ).exists()

    return render(request, 'skills/skill_detail.html', {
        'skill': skill,
        'liked': liked,
        'in_cart': in_cart,
        'comments': comments,
    })


@require_POST
@login_required
def toggle_like(request, pk):
    skill = get_object_or_404(Skill, pk=pk)

    try:
        with transaction.atomic():
            like = Like.objects.filter(
                user=request.user,
                skill=skill,
            ).first()

            if like:
                like.delete()
                liked = False
            else:
                Like.objects.create(
                    user=request.user,
                    skill=skill,
                )
                liked = True

    except IntegrityError:
        liked = Like.objects.filter(
            user=request.user,
            skill=skill,
        ).exists()

    like_count = Like.objects.filter(
        skill=skill
    ).count()

    return JsonResponse({
        'liked': liked,
        'like_count': like_count,
    })


def _safe_next(request):
    target = (
        request.POST.get('next')
        or request.GET.get('next')
        or ''
    )

    if target and url_has_allowed_host_and_scheme(
        target,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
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
            password=password,
        )

        if user is not None:
            auth_login(request, user)
            messages.success(
                request,
                'با موفقیت وارد حساب شدید.',
            )
            return redirect(next_url or 'skill_list')

        return render(request, 'skills/login.html', {
            'error': 'نام کاربری یا رمز عبور اشتباه است.',
            'username': username,
            'next': next_url,
        })

    return render(request, 'skills/login.html', {
        'next': next_url,
    })


@require_POST
def logout(request):
    auth_logout(request)
    messages.info(request, 'از حساب کاربری خارج شدید.')
    return redirect('skill_list')


def _register_ctx(request):
    data = (
        request.POST.copy()
        if request.method == 'POST'
        else {}
    )

    data.pop('password', None)
    data.pop('confirm_password', None)

    return {
        'form_data': data,
        'majors': MAJORS,
    }


def register(request):
    if request.user.is_authenticated:
        return redirect('skill_list')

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

        def register_error(error_message):
            return render(request, 'skills/register.html', {
                **_register_ctx(request),
                'error': error_message,
            })

        if not all([
            first_name, last_name, username, student_id,
            email, major, password, confirm_password,
        ]):
            return register_error(
                'تمام فیلدها را تکمیل کنید.'
            )

        if not terms:
            return register_error(
                'باید قوانین سامانه را بپذیرید.'
            )

        if password != confirm_password:
            return register_error(
                'رمزهای عبور یکسان نیستند.'
            )

        if len(password) < 8:
            return register_error(
                'رمز عبور باید حداقل ۸ کاراکتر باشد.'
            )

        if major not in dict(MAJORS):
            return register_error(
                'رشته تحصیلی انتخاب‌شده معتبر نیست.'
            )

        if User.objects.filter(username=username).exists():
            return register_error(
                'این نام کاربری قبلاً ثبت شده است.'
            )

        if User.objects.filter(email=email).exists():
            return register_error(
                'این ایمیل قبلاً ثبت شده است.'
            )

        if StudentProfile.objects.filter(
            student_id=student_id
        ).exists():
            return register_error(
                'این شماره دانشجویی قبلاً ثبت شده است.'
            )

        try:
            with transaction.atomic():
                user = User.objects.create_user(
                    username=username,
                    email=email,
                    password=password,
                    first_name=first_name,
                    last_name=last_name,
                )

                StudentProfile.objects.create(
                    user=user,
                    student_id=student_id,
                    major=major,
                )

                Profile.objects.get_or_create(user=user)
                UserPreferences.objects.get_or_create(user=user)

            auth_login(request, user)

            messages.success(
                request,
                'ثبت‌نام با موفقیت انجام شد.',
            )

            return redirect('skill_list')

        except IntegrityError:
            return register_error(
                'این اطلاعات قبلاً ثبت شده‌اند.'
            )

    return render(
        request,
        'skills/register.html',
        _register_ctx(request),
    )


@login_required
def profile(request):
    profile_obj, _ = Profile.objects.get_or_create(
        user=request.user
    )

    student = StudentProfile.objects.filter(
        user=request.user
    ).first()

    preferences, _ = UserPreferences.objects.get_or_create(
        user=request.user
    )

    if request.method == 'POST':
        action = request.POST.get('action', '').strip()

        # فقط ذخیره عکس پروفایل
        if action == 'upload_image':
            form = ProfileImageForm(
                request.POST,
                request.FILES,
                instance=profile_obj,
            )

            if form.is_valid():
                form.save()

                messages.success(
                    request,
                    'عکس پروفایل با موفقیت تغییر کرد.',
                )

                return redirect('profile')

            messages.error(
                request,
                'تصویر انتخاب‌شده معتبر نیست.',
            )

            preferences_form = UserPreferencesForm(
                instance=preferences
            )

        # فقط ذخیره تنظیمات کاربر
        elif action == 'save_preferences':
            preferences_form = UserPreferencesForm(
                request.POST,
                instance=preferences,
            )

            if preferences_form.is_valid():
                preferences_form.save()

                messages.success(
                    request,
                    'تنظیمات با موفقیت ذخیره شد.',
                )

                return redirect('profile')

            messages.error(
                request,
                'اطلاعات تنظیمات معتبر نیست.',
            )

            form = ProfileImageForm(
                instance=profile_obj
            )

        else:
            messages.error(
                request,
                'نوع درخواست مشخص نیست.',
            )

            form = ProfileImageForm(
                instance=profile_obj
            )

            preferences_form = UserPreferencesForm(
                instance=preferences
            )

    else:
        form = ProfileImageForm(
            instance=profile_obj
        )

        preferences_form = UserPreferencesForm(
            instance=preferences
        )

    liked_skills = Skill.objects.filter(
        likes__user=request.user
    ).annotate(
        like_count=Count('likes', distinct=True)
    ).distinct()

    return render(request, 'skills/profile.html', {
        'profile': profile_obj,
        'student': student,
        'student_profile': student,
        'user_preferences': preferences,
        'preferences': preferences,
        'form': form,
        'image_form': form,
        'preferences_form': preferences_form,
        'liked_skills': liked_skills,
        'major_label': MAJOR_LABELS.get(
            student.major,
            'سایر',
        ) if student else '',
    })


@login_required
@require_POST
def upload_image(request):
    profile_obj, _ = Profile.objects.get_or_create(
        user=request.user
    )

    form = ProfileImageForm(
        request.POST,
        request.FILES,
        instance=profile_obj,
    )

    if form.is_valid():
        form.save()

        messages.success(
            request,
            'تصویر پروفایل با موفقیت تغییر کرد.',
        )
    else:
        messages.error(
            request,
            'تصویر انتخاب‌شده معتبر نیست.',
        )

    return redirect('profile')


@login_required
@require_POST
def save_preferences(request):
    preferences, _ = UserPreferences.objects.get_or_create(
        user=request.user
    )

    form = UserPreferencesForm(
        request.POST,
        instance=preferences,
    )

    if form.is_valid():
        form.save()

        messages.success(
            request,
            'تنظیمات ذخیره شد.',
        )
    else:
        messages.error(
            request,
            'اطلاعات تنظیمات معتبر نیست.',
        )

    return redirect('profile')


def about(request):
    return render(request, 'skills/about.html')


def contact(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        subject = request.POST.get('subject', '').strip()
        message = request.POST.get('message', '').strip()

        if not all([name, email, subject, message]):
            return render(request, 'skills/contact.html', {
                'error': 'تمام فیلدها را تکمیل کنید.',
                'form_data': request.POST,
            })

        contactmessage.objects.create(
            name=name,
            email=email,
            subject=subject,
            message=message,
        )

        messages.success(
            request,
            'پیام شما با موفقیت ارسال شد.',
        )

        return redirect('contact')

    return render(request, 'skills/contact.html')
