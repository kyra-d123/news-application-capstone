"""Forms for user registration, articles, subscriptions, and newsletters."""

from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import Article, CustomUser, Newsletter, Publisher


class CustomUserCreationForm(UserCreationForm):
    """Register a new user with a selected application role."""

    email = forms.EmailField(
        required=True,
    )

    class Meta:
        model = CustomUser
        fields = (
            "username",
            "email",
            "first_name",
            "last_name",
            "role",
            "password1",
            "password2",
        )


class ArticleForm(forms.ModelForm):
    """Create or edit an article."""

    class Meta:
        model = Article
        fields = (
            "title",
            "content",
            "publisher",
        )


class SubscriptionForm(forms.ModelForm):
    """Manage a reader's publisher and journalist subscriptions."""

    class Meta:
        model = CustomUser
        fields = (
            "subscribed_publishers",
            "subscribed_journalists",
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["subscribed_publishers"].queryset = (
            Publisher.objects.all()
        )

        self.fields["subscribed_journalists"].queryset = (
            CustomUser.objects.filter(
                role="journalist"
            )
        )


class NewsletterForm(forms.ModelForm):
    """Create or edit a newsletter using approved articles."""

    class Meta:
        model = Newsletter
        fields = (
            "title",
            "description",
            "articles",
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["articles"].queryset = (
            Article.objects.filter(
                approved=True
            )
        )