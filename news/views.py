"""Web and REST API views for the News Application."""

import requests

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from .forms import (
    ArticleForm,
    CustomUserCreationForm,
    NewsletterForm,
    SubscriptionForm,
)
from .models import Article, CustomUser, Newsletter
from .serializers import ArticleSerializer


# Role constants

ROLE_READER = "reader"
ROLE_EDITOR = "editor"
ROLE_JOURNALIST = "journalist"


# Helper functions

def user_has_role(user, *roles):
    """Return True when the user has one of the supplied roles."""

    return user.role in roles


def get_article_subscriber_emails(article):
    """Return email addresses of readers subscribed to an article source."""

    readers = CustomUser.objects.filter(role=ROLE_READER)

    recipient_emails = []

    for reader in readers:
        subscribed_to_author = (
            reader.subscribed_journalists.filter(
                id=article.author.id
            ).exists()
        )

        subscribed_to_publisher = False

        if article.publisher:
            subscribed_to_publisher = (
                reader.subscribed_publishers.filter(
                    id=article.publisher.id
                ).exists()
            )

        if subscribed_to_author or subscribed_to_publisher:
            if reader.email:
                recipient_emails.append(reader.email)

    return recipient_emails


def email_article_to_subscribers(article):
    """Email an approved article to its subscribed readers."""

    recipient_emails = get_article_subscriber_emails(article)

    if not recipient_emails:
        return

    send_mail(
        subject=f"New article: {article.title}",
        message=(
            f"{article.title}\n\n"
            f"By: {article.author.username}\n\n"
            f"{article.content}"
        ),
        from_email=None,
        recipient_list=recipient_emails,
        fail_silently=False,
    )


def build_approval_data(article):
    """Create the data sent to the approved-article API."""

    return {
        "id": article.id,
        "title": article.title,
        "content": article.content,
        "author": article.author.username,
        "publisher": (
            article.publisher.name
            if article.publisher
            else None
        ),
        "approved": article.approved,
        "created_at": article.created_at.isoformat(),
    }


def notify_approved_article_api(request, article):
    """Send approved article data to the internal REST API."""

    approval_data = build_approval_data(article)

    api_url = request.build_absolute_uri(
        reverse("api_approved_article")
    )

    try:
        response = requests.post(
            api_url,
            json=approval_data,
            timeout=5,
        )

        response.raise_for_status()

    except requests.RequestException:
        messages.warning(
            request,
            (
                "The article was approved, but the API "
                "notification could not be completed."
            ),
        )


def journalist_owns_newsletter(user, newsletter):
    """Check whether a journalist owns the specified newsletter."""

    return (
        user.role == ROLE_JOURNALIST
        and newsletter.author == user
    )


# General website views

def home(request):
    """Display all approved news articles."""

    articles = Article.objects.filter(
        approved=True
    ).order_by("-created_at")

    return render(
        request,
        "news/home.html",
        {"articles": articles},
    )


def register(request):
    """Register a new user."""

    if request.method == "POST":
        form = CustomUserCreationForm(request.POST)

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Your account has been created. You can now log in.",
            )

            return redirect("login")

    else:
        form = CustomUserCreationForm()

    return render(
        request,
        "news/register.html",
        {"form": form},
    )


# Article website views

@login_required
def article_create(request):
    """Allow journalists to submit a new article."""

    if not user_has_role(request.user, ROLE_JOURNALIST):
        messages.error(
            request,
            "Only journalists can create articles.",
        )
        return redirect("home")

    if request.method == "POST":
        form = ArticleForm(request.POST)

        if form.is_valid():
            article = form.save(commit=False)

            article.author = request.user
            article.approved = False
            article.save()

            messages.success(
                request,
                "Your article has been submitted for editor approval.",
            )

            return redirect("home")

    else:
        form = ArticleForm()

    return render(
        request,
        "news/article_form.html",
        {"form": form},
    )


@login_required
def my_articles(request):
    """Display articles created by the logged-in journalist."""

    if not user_has_role(request.user, ROLE_JOURNALIST):
        messages.error(
            request,
            "Only journalists can manage articles.",
        )
        return redirect("home")

    articles = Article.objects.filter(
        author=request.user
    ).order_by("-created_at")

    return render(
        request,
        "news/my_articles.html",
        {"articles": articles},
    )


@login_required
def article_update(request, article_id):
    """Allow a journalist to edit one of their own articles."""

    if not user_has_role(request.user, ROLE_JOURNALIST):
        messages.error(
            request,
            "Only journalists can edit articles.",
        )
        return redirect("home")

    article = get_object_or_404(
        Article,
        id=article_id,
        author=request.user,
    )

    if request.method == "POST":
        form = ArticleForm(
            request.POST,
            instance=article,
        )

        if form.is_valid():
            updated_article = form.save(commit=False)

            # Edited articles require editor approval again.
            updated_article.approved = False
            updated_article.save()

            messages.success(
                request,
                (
                    "Your article has been updated and "
                    "submitted for approval again."
                ),
            )

            return redirect("my_articles")

    else:
        form = ArticleForm(instance=article)

    return render(
        request,
        "news/article_form.html",
        {
            "form": form,
            "editing": True,
        },
    )


@login_required
def article_delete(request, article_id):
    """Allow a journalist to delete one of their own articles."""

    if not user_has_role(request.user, ROLE_JOURNALIST):
        messages.error(
            request,
            "Only journalists can delete articles.",
        )
        return redirect("home")

    article = get_object_or_404(
        Article,
        id=article_id,
        author=request.user,
    )

    if request.method == "POST":
        article.delete()

        messages.success(
            request,
            "Article deleted successfully.",
        )

        return redirect("my_articles")

    return render(
        request,
        "news/article_confirm_delete.html",
        {"article": article},
    )


# Editor views

@login_required
def editor_dashboard(request):
    """Display unapproved articles for editors to review."""

    if not user_has_role(request.user, ROLE_EDITOR):
        messages.error(
            request,
            "Only editors can review submitted articles.",
        )
        return redirect("home")

    pending_articles = Article.objects.filter(
        approved=False
    ).order_by("created_at")

    return render(
        request,
        "news/editor_dashboard.html",
        {"pending_articles": pending_articles},
    )


@login_required
def approve_article(request, article_id):
    """Approve an article and notify its subscribers."""

    if not user_has_role(request.user, ROLE_EDITOR):
        messages.error(
            request,
            "Only editors can approve articles.",
        )
        return redirect("home")

    article = get_object_or_404(
        Article,
        id=article_id,
    )

    if request.method == "POST":
        article.approved = True
        article.save()

        email_article_to_subscribers(article)

        notify_approved_article_api(
            request,
            article,
        )

        messages.success(
            request,
            f'"{article.title}" has been approved.',
        )

    return redirect("editor_dashboard")


# Subscription views

@login_required
def manage_subscriptions(request):
    """Allow readers to manage subscriptions."""

    if not user_has_role(request.user, ROLE_READER):
        messages.error(
            request,
            "Only readers can manage subscriptions.",
        )
        return redirect("home")

    if request.method == "POST":
        form = SubscriptionForm(
            request.POST,
            instance=request.user,
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Your subscriptions have been updated.",
            )

            return redirect("subscriptions")

    else:
        form = SubscriptionForm(instance=request.user)

    return render(
        request,
        "news/subscriptions.html",
        {"form": form},
    )


# Article REST API

@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def api_article_list(request):
    """List approved articles or create a new article."""

    if request.method == "GET":
        articles = Article.objects.filter(
            approved=True
        ).order_by("-created_at")

        serializer = ArticleSerializer(
            articles,
            many=True,
        )

        return Response(serializer.data)

    if not user_has_role(request.user, ROLE_JOURNALIST):
        return Response(
            {
                "detail": (
                    "Only journalists can create articles."
                )
            },
            status=status.HTTP_403_FORBIDDEN,
        )

    serializer = ArticleSerializer(
        data=request.data
    )

    if serializer.is_valid():
        serializer.save(
            author=request.user,
            approved=False,
        )

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED,
        )

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST,
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def api_subscribed_articles(request):
    """Return approved articles from a reader's subscriptions."""

    if not user_has_role(request.user, ROLE_READER):
        return Response(
            {
                "detail": (
                    "Only readers can view subscribed articles."
                )
            },
            status=status.HTTP_403_FORBIDDEN,
        )

    subscribed_publishers = (
        request.user.subscribed_publishers.all()
    )

    subscribed_journalists = (
        request.user.subscribed_journalists.all()
    )

    articles = (
        Article.objects
        .filter(approved=True)
        .filter(
            Q(publisher__in=subscribed_publishers)
            | Q(author__in=subscribed_journalists)
        )
        .distinct()
        .order_by("-created_at")
    )

    serializer = ArticleSerializer(
        articles,
        many=True,
    )

    return Response(serializer.data)


@api_view(["GET", "PUT", "DELETE"])
@permission_classes([IsAuthenticated])
def api_article_detail(request, article_id):
    """Retrieve, update, or delete an article."""

    article = get_object_or_404(
        Article,
        id=article_id,
    )

    if request.method == "GET":
        if not article.approved:
            can_view_unapproved = (
                user_has_role(request.user, ROLE_EDITOR)
                or article.author == request.user
            )

            if not can_view_unapproved:
                return Response(
                    {
                        "detail": (
                            "This article has not been approved."
                        )
                    },
                    status=status.HTTP_403_FORBIDDEN,
                )

        serializer = ArticleSerializer(article)

        return Response(serializer.data)

    if request.method == "PUT":
        if not user_has_role(
            request.user,
            ROLE_EDITOR,
            ROLE_JOURNALIST,
        ):
            return Response(
                {
                    "detail": (
                        "You do not have permission "
                        "to update articles."
                    )
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        if (
            request.user.role == ROLE_JOURNALIST
            and article.author != request.user
        ):
            return Response(
                {
                    "detail": (
                        "Journalists can only update "
                        "their own articles."
                    )
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        serializer = ArticleSerializer(
            article,
            data=request.data,
        )

        if serializer.is_valid():
            updated_article = serializer.save()

            if request.user.role == ROLE_JOURNALIST:
                updated_article.approved = False
                updated_article.save()

            return Response(serializer.data)

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST,
        )

    if not user_has_role(
        request.user,
        ROLE_EDITOR,
        ROLE_JOURNALIST,
    ):
        return Response(
            {
                "detail": (
                    "You do not have permission "
                    "to delete articles."
                )
            },
            status=status.HTTP_403_FORBIDDEN,
        )

    if (
        request.user.role == ROLE_JOURNALIST
        and article.author != request.user
    ):
        return Response(
            {
                "detail": (
                    "Journalists can only delete "
                    "their own articles."
                )
            },
            status=status.HTTP_403_FORBIDDEN,
        )

    article.delete()

    return Response(
        status=status.HTTP_204_NO_CONTENT,
    )


@api_view(["POST"])
@permission_classes([AllowAny])
def api_approved_article(request):
    """Receive and log data for an approved article."""

    article_data = request.data

    print("\n--- APPROVED ARTICLE API LOG ---")
    print(f"Article ID: {article_data.get('id')}")
    print(f"Title: {article_data.get('title')}")
    print(f"Author: {article_data.get('author')}")
    print(f"Publisher: {article_data.get('publisher')}")
    print(f"Approved: {article_data.get('approved')}")
    print("--------------------------------\n")

    return Response(
        {
            "message": "Approved article logged successfully.",
            "article": article_data,
        },
        status=status.HTTP_201_CREATED,
    )


# Newsletter views

def newsletter_list(request):
    """Display all newsletters."""

    newsletters = Newsletter.objects.all().order_by(
        "-created_at"
    )

    return render(
        request,
        "news/newsletter_list.html",
        {"newsletters": newsletters},
    )


@login_required
def newsletter_create(request):
    """Allow journalists and editors to create newsletters."""

    if not user_has_role(
        request.user,
        ROLE_JOURNALIST,
        ROLE_EDITOR,
    ):
        messages.error(
            request,
            "Only journalists and editors can create newsletters.",
        )
        return redirect("newsletter_list")

    if request.method == "POST":
        form = NewsletterForm(request.POST)

        if form.is_valid():
            newsletter = form.save(commit=False)
            newsletter.author = request.user
            newsletter.save()

            form.save_m2m()

            messages.success(
                request,
                "Newsletter created successfully.",
            )

            return redirect("newsletter_list")

    else:
        form = NewsletterForm()

    return render(
        request,
        "news/newsletter_form.html",
        {"form": form},
    )


@login_required
def newsletter_update(request, newsletter_id):
    """Allow journalists and editors to edit newsletters."""

    if not user_has_role(
        request.user,
        ROLE_JOURNALIST,
        ROLE_EDITOR,
    ):
        messages.error(
            request,
            "Only journalists and editors can edit newsletters.",
        )
        return redirect("newsletter_list")

    newsletter = get_object_or_404(
        Newsletter,
        id=newsletter_id,
    )

    if (
        request.user.role == ROLE_JOURNALIST
        and not journalist_owns_newsletter(
            request.user,
            newsletter,
        )
    ):
        messages.error(
            request,
            "Journalists can only edit their own newsletters.",
        )
        return redirect("newsletter_list")

    if request.method == "POST":
        form = NewsletterForm(
            request.POST,
            instance=newsletter,
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Newsletter updated successfully.",
            )

            return redirect("newsletter_list")

    else:
        form = NewsletterForm(instance=newsletter)

    return render(
        request,
        "news/newsletter_form.html",
        {
            "form": form,
            "editing": True,
        },
    )


@login_required
def newsletter_delete(request, newsletter_id):
    """Allow journalists and editors to delete newsletters."""

    if not user_has_role(
        request.user,
        ROLE_JOURNALIST,
        ROLE_EDITOR,
    ):
        messages.error(
            request,
            "Only journalists and editors can delete newsletters.",
        )
        return redirect("newsletter_list")

    newsletter = get_object_or_404(
        Newsletter,
        id=newsletter_id,
    )

    if (
        request.user.role == ROLE_JOURNALIST
        and not journalist_owns_newsletter(
            request.user,
            newsletter,
        )
    ):
        messages.error(
            request,
            "Journalists can only delete their own newsletters.",
        )
        return redirect("newsletter_list")

    if request.method == "POST":
        newsletter.delete()

        messages.success(
            request,
            "Newsletter deleted successfully.",
        )

        return redirect("newsletter_list")

    return render(
        request,
        "news/newsletter_confirm_delete.html",
        {"newsletter": newsletter},
    )