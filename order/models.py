
from django.db import models
from django.contrib.auth.models import User
from skills.models import Skill


class Cart(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='cart_items',
    )

    skill = models.ForeignKey(
        Skill,
        on_delete=models.CASCADE,
        related_name='cart_items',
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'skill'],
                name='unique_user_skill_cart',
            )
        ]
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.username} - {self.skill.name}'


class Comment(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='skill_comments',
    )

    skill = models.ForeignKey(
        Skill,
        on_delete=models.CASCADE,
        related_name='comments',
    )

    text = models.TextField()

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.username} - {self.skill.name}'
