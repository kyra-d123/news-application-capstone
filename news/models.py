"""Database models for users, publishers, articles, and newsletters."""

from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    """User account with a role and optional news subscriptions."""

    ROLE_CHOICES = [
        ("reader", "Reader"),
        ("editor", "Editor"),
        ("journalist", "Journalist"),
    ]

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default="reader",
    )

    subscribed_publishers = models.ManyToManyField(
        "Publisher",
        blank=True,
        related_name="subscribers",
    )

    subscribed_journalists = models.ManyToManyField(
        "self",
        blank=True,
        symmetrical=False,
        related_name="journalist_subscribers",
    )

    def __str__(self):
        """Return the username when displaying the user."""

        return self.username


class Publisher(models.Model):
    """News publisher with associated editors and journalists."""

    name = models.CharField(
        max_length=150,
        unique=True,
    )

    description = models.TextField(
        blank=True,
    )

    editors = models.ManyToManyField(
        CustomUser,
        blank=True,
        related_name="editor_publishers",
        limit_choices_to={"role": "editor"},
    )

    journalists = models.ManyToManyField(
        CustomUser,
        blank=True,
        related_name="journalist_publishers",
        limit_choices_to={"role": "journalist"},
    )

    def __str__(self):
        """Return the publisher name."""

        return self.name


class Article(models.Model):
    """News article written by a journalist."""

    title = models.CharField(
        max_length=200,
    )

    content = models.TextField()

    author = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name="articles",
        limit_choices_to={"role": "journalist"},
    )

    publisher = models.ForeignKey(
        Publisher,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="articles",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    approved = models.BooleanField(
        default=False,
    )

    def __str__(self):
        """Return the article title."""

        return self.title


class Newsletter(models.Model):
    """Curated collection of approved news articles."""

    title = models.CharField(
        max_length=200,
    )

    description = models.TextField()

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    author = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name="newsletters",
    )

    articles = models.ManyToManyField(
        Article,
        blank=True,
        related_name="newsletters",
    )

    def __str__(self):
        """Return the newsletter title."""

        return self.title