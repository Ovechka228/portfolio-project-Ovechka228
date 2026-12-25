from django.contrib.auth.models import User
from django.db import models


class Quiz(models.Model):
    title = models.CharField(max_length=200, verbose_name="Назва вікторини")
    description = models.TextField(blank=True, verbose_name="Опис")
    creator = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="quizzes",
        verbose_name="Автор",
    )
    time_limit = models.PositiveIntegerField(
        default=120,
        verbose_name="Час на всю вікторину (сек)",
        help_text="Час на всю вікторину в секундах",
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата створення")

    def __str__(self):
        return self.title


class Question(models.Model):
    QUESTION_TYPES = [
        ("single", "Один правильний варіант"),
        ("multiple", "Кілька правильних варіантів"),
    ]

    quiz = models.ForeignKey(
        Quiz,
        on_delete=models.CASCADE,
        related_name="questions",
        verbose_name="Вікторина",
    )
    text = models.TextField(verbose_name="Текст запитання")
    question_type = models.CharField(
        max_length=20,
        choices=QUESTION_TYPES,
        default="single",
        verbose_name="Тип запитання",
    )
    media_file = models.FileField(
        upload_to="question_media/",
        blank=True,
        null=True,
        verbose_name="Медіафайл",
    )

    def __str__(self):
        return self.text[:50]


class Answer(models.Model):
    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name="answers",
        verbose_name="Запитання",
    )
    text = models.CharField(max_length=255, verbose_name="Варіант відповіді")
    is_correct = models.BooleanField(default=False, verbose_name="Правильна відповідь")

    def __str__(self):
        return self.text
