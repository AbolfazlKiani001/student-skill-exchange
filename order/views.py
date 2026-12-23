
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from skills.models import Skill, Like
from .models import Cart, Comment


# افزودن مهارت به سبد یادگیری
@login_required(login_url='login')
@require_POST
def add_cart(request, skill_id):
    skill = get_object_or_404(Skill, id=skill_id)

    Cart.objects.get_or_create(
        user=request.user,
        skill=skill
    )

    return redirect('cart_list')


# نمایش سبد یادگیری
@login_required(login_url='login')
def cart_list(request):
    carts = Cart.objects.filter(
        user=request.user
    ).select_related('skill')

    return render(request, 'order/cart.html', {
        'carts': carts
    })


# ثبت لایک
@login_required(login_url='login')
@require_POST
def add_like(request, skill_id):
    skill = get_object_or_404(Skill, id=skill_id)

    Like.objects.get_or_create(
        user=request.user,
        skill=skill
    )

    return redirect('like_list')


# نمایش لایک‌ها
@login_required(login_url='login')
def like_list(request):
    likes = Like.objects.filter(
        user=request.user
    ).select_related('skill')

    return render(request, 'order/like.html', {
        'likes': likes
    })


# ثبت کامنت
@login_required(login_url='login')
@require_POST
def add_comment(request, skill_id):
    skill = get_object_or_404(Skill, id=skill_id)
    text = request.POST.get('text', '').strip()

    if text:
        Comment.objects.create(
            user=request.user,
            skill=skill,
            text=text
        )

    return redirect('skill_detail', skill_id=skill.id)


# نمایش کامنت‌ها
@login_required(login_url='login')
def comment_list(request):
    comments = Comment.objects.select_related(
        'user', 'skill'
    ).order_by('-created_at')

    return render(request, 'order/comment.html', {
        'comments': comments
    })
