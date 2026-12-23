
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.db import IntegrityError, transaction

from skills.models import Skill, Like
from .models import Cart, Comment


# افزودن مهارت به سبد یادگیری
@login_required(login_url='login')
@require_POST
def add_cart(request, skill_id):
    skill = get_object_or_404(Skill, id=skill_id)

    try:
        with transaction.atomic():
            cart, created = Cart.objects.get_or_create(
                user=request.user,
                skill=skill,
            )
    except IntegrityError:
        created = False

    if created:
        messages.success(
            request,
            'مهارت با موفقیت به سبد یادگیری اضافه شد.',
        )
    else:
        messages.warning(
            request,
            'این مهارت قبلاً به سبد یادگیری شما اضافه شده است.',
        )

    return redirect('cart_list')


# نمایش سبد یادگیری
@login_required(login_url='login')
def cart_list(request):
    carts = Cart.objects.filter(
        user=request.user
    ).select_related(
        'skill'
    ).order_by('-id')

    return render(request, 'order/cart.html', {
        'carts': carts,
    })


# ثبت علاقه‌مندی
@login_required(login_url='login')
@require_POST
def add_like(request, skill_id):
    skill = get_object_or_404(Skill, id=skill_id)

    try:
        with transaction.atomic():
            like, created = Like.objects.get_or_create(
                user=request.user,
                skill=skill,
            )
    except IntegrityError:
        created = False

    if created:
        messages.success(
            request,
            'مهارت با موفقیت به علاقه‌مندی‌ها اضافه شد.',
        )
    else:
        messages.warning(
            request,
            'این مهارت قبلاً در علاقه‌مندی‌های شما وجود دارد.',
        )

    return redirect('like_list')


# نمایش علاقه‌مندی‌ها
@login_required(login_url='login')
def like_list(request):
    likes = Like.objects.filter(
        user=request.user
    ).select_related(
        'skill'
    ).order_by('-id')

    return render(request, 'order/like.html', {
        'likes': likes,
    })


# ثبت نظر
@login_required(login_url='login')
@require_POST
def add_comment(request, skill_id):
    skill = get_object_or_404(Skill, id=skill_id)
    text = request.POST.get('text', '').strip()

    if not text:
        messages.warning(
            request,
            'متن نظر نمی‌تواند خالی باشد.',
        )
        return redirect('skill_detail', skill_id=skill.id)

    if len(text) > 5000:
        messages.warning(
            request,
            'متن نظر نباید بیشتر از ۵۰۰۰ کاراکتر باشد.',
        )
        return redirect('skill_detail', skill_id=skill.id)

    Comment.objects.create(
        user=request.user,
        skill=skill,
        text=text,
    )

    messages.success(
        request,
        'نظر شما با موفقیت ثبت شد.',
    )

    return redirect('skill_detail', skill_id=skill.id)


# نمایش همه نظرات
@login_required(login_url='login')
def comment_list(request):
    comments = Comment.objects.select_related(
        'user',
        'skill',
    ).order_by('-created_at')

    return render(request, 'order/comment.html', {
        'comments': comments,
    })


# حذف مهارت از سبد یادگیری
@login_required(login_url='login')
@require_POST
def remove_cart(request, cart_id):
    cart = get_object_or_404(
        Cart,
        id=cart_id,
        user=request.user,
    )

    cart.delete()

    messages.success(
        request,
        'مهارت از سبد یادگیری حذف شد.',
    )

    return redirect('cart_list')


# حذف مهارت از علاقه‌مندی‌ها
@login_required(login_url='login')
@require_POST
def remove_like(request, like_id):
    like = get_object_or_404(
        Like,
        id=like_id,
        user=request.user,
    )

    like.delete()

    messages.success(
        request,
        'مهارت از علاقه‌مندی‌ها حذف شد.',
    )

    return redirect('like_list')
