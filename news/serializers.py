from rest_framework import serializers

from .models import Article, CustomUser, Newsletter, Publisher


class PublisherSerializer(serializers.ModelSerializer):
    """Serialize publisher data."""

    class Meta:
        model = Publisher
        fields = (
            "id",
            "name",
            "description",
        )


class UserSerializer(serializers.ModelSerializer):
    """Serialize basic user information."""

    class Meta:
        model = CustomUser
        fields = (
            "id",
            "username",
            "email",
            "role",
        )


class ArticleSerializer(serializers.ModelSerializer):
    """Serialize article data for the REST API."""

    author_name = serializers.CharField(
        source="author.username",
        read_only=True,
    )

    publisher_name = serializers.CharField(
        source="publisher.name",
        read_only=True,
        allow_null=True,
    )

    class Meta:
        model = Article
        fields = (
            "id",
            "title",
            "content",
            "author",
            "author_name",
            "publisher",
            "publisher_name",
            "created_at",
            "approved",
        )

        read_only_fields = (
            "author",
            "created_at",
            "approved",
        )


class NewsletterSerializer(serializers.ModelSerializer):
    """Serialize newsletter data."""

    class Meta:
        model = Newsletter
        fields = (
            "id",
            "title",
            "description",
            "created_at",
            "author",
            "articles",
        )

        read_only_fields = (
            "created_at",
            "author",
        )