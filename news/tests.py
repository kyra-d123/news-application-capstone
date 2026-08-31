from unittest.mock import patch

from django.urls import reverse
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from .models import Article, CustomUser, Newsletter, Publisher


class NewsAPITestCase(APITestCase):
    """Automated tests for the News Application API."""

    def setUp(self):
        """Create users and sample data used by the tests."""

        self.reader = CustomUser.objects.create_user(
            username="reader_test",
            email="reader@example.com",
            password="TestPassword123!",
            role="reader",
        )

        self.journalist = CustomUser.objects.create_user(
            username="journalist_test",
            email="journalist@example.com",
            password="TestPassword123!",
            role="journalist",
        )

        self.other_journalist = CustomUser.objects.create_user(
            username="other_journalist",
            email="other@example.com",
            password="TestPassword123!",
            role="journalist",
        )

        self.editor = CustomUser.objects.create_user(
            username="editor_test",
            email="editor@example.com",
            password="TestPassword123!",
            role="editor",
        )

        self.publisher = Publisher.objects.create(
            name="Test Publisher",
            description="Publisher used during automated testing.",
        )

        self.other_publisher = Publisher.objects.create(
            name="Other Publisher",
            description="Another publisher used for testing.",
        )

        self.approved_article = Article.objects.create(
            title="Approved Article",
            content="This article has already been approved.",
            author=self.journalist,
            publisher=self.publisher,
            approved=True,
        )

        self.pending_article = Article.objects.create(
            title="Pending Article",
            content="This article is waiting for approval.",
            author=self.journalist,
            publisher=self.publisher,
            approved=False,
        )

        self.other_article = Article.objects.create(
            title="Unrelated Article",
            content="This article belongs to another journalist.",
            author=self.other_journalist,
            publisher=self.other_publisher,
            approved=True,
        )

        self.reader.subscribed_journalists.add(
            self.journalist
        )

        self.reader.subscribed_publishers.add(
            self.publisher
        )

        self.reader_token = Token.objects.create(
            user=self.reader
        )

        self.journalist_token = Token.objects.create(
            user=self.journalist
        )

        self.editor_token = Token.objects.create(
            user=self.editor
        )

    def test_article_list_requires_authentication(self):
        """Unauthenticated users should not access the article API."""

        url = reverse("api_article_list")

        response = self.client.get(url)

        self.assertEqual(
            response.status_code,
            401,
        )

    def test_reader_can_view_approved_articles(self):
        """Authenticated readers can view approved articles."""

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Token {self.reader_token.key}"
        )

        url = reverse("api_article_list")

        response = self.client.get(url)

        self.assertEqual(
            response.status_code,
            200,
        )

        returned_titles = [
            article["title"]
            for article in response.data
        ]

        self.assertIn(
            "Approved Article",
            returned_titles,
        )

        self.assertIn(
            "Unrelated Article",
            returned_titles,
        )

        self.assertNotIn(
            "Pending Article",
            returned_titles,
        )


    def test_reader_only_receives_subscribed_articles(self):
        """Readers should only receive articles from their subscriptions."""

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Token {self.reader_token.key}"
        )

        url = reverse("api_subscribed_articles")

        response = self.client.get(url)

        self.assertEqual(
            response.status_code,
            200,
        )

        returned_titles = [
            article["title"]
            for article in response.data
        ]

        self.assertIn(
            "Approved Article",
            returned_titles,
        )

        self.assertNotIn(
            "Unrelated Article",
            returned_titles,
        )

        self.assertNotIn(
            "Pending Article",
            returned_titles,
        )


    def test_journalist_cannot_use_subscribed_articles_endpoint(self):
        """Journalists should not use the reader subscription endpoint."""

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Token {self.journalist_token.key}"
        )

        url = reverse("api_subscribed_articles")

        response = self.client.get(url)

        self.assertEqual(
            response.status_code,
            403,
        )

    def test_journalist_can_create_article(self):
        """Journalists should be able to create articles through the API."""

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Token {self.journalist_token.key}"
        )

        url = reverse("api_article_list")

        data = {
            "title": "Created Through API",
            "content": "This article was created during an automated test.",
            "publisher": self.publisher.id,
        }

        response = self.client.post(
            url,
            data,
            format="json",
        )

        self.assertEqual(
            response.status_code,
            201,
        )

        self.assertTrue(
            Article.objects.filter(
                title="Created Through API"
            ).exists()
        )

        article = Article.objects.get(
            title="Created Through API"
        )

        self.assertEqual(
            article.author,
            self.journalist,
        )

        self.assertFalse(
            article.approved
        )


    def test_reader_cannot_create_article(self):
        """Readers should not be able to create articles."""

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Token {self.reader_token.key}"
        )

        url = reverse("api_article_list")

        data = {
            "title": "Reader Article",
            "content": "Readers should not be allowed to create this.",
            "publisher": self.publisher.id,
        }

        response = self.client.post(
            url,
            data,
            format="json",
        )

        self.assertEqual(
            response.status_code,
            403,
        )


    def test_journalist_can_update_own_article(self):
        """Journalists should be able to update their own articles."""

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Token {self.journalist_token.key}"
        )

        url = reverse(
            "api_article_detail",
            args=[self.pending_article.id],
        )

        data = {
            "title": "Updated Pending Article",
            "content": "The journalist updated this article.",
            "publisher": self.publisher.id,
        }

        response = self.client.put(
            url,
            data,
            format="json",
        )

        self.assertEqual(
            response.status_code,
            200,
        )

        self.pending_article.refresh_from_db()

        self.assertEqual(
            self.pending_article.title,
            "Updated Pending Article",
        )

        self.assertFalse(
            self.pending_article.approved
        )


    def test_journalist_cannot_update_another_journalists_article(self):
        """Journalists should not update another journalist's article."""

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Token {self.journalist_token.key}"
        )

        url = reverse(
            "api_article_detail",
            args=[self.other_article.id],
        )

        data = {
            "title": "Unauthorised Change",
            "content": "This update should be rejected.",
            "publisher": self.other_publisher.id,
        }

        response = self.client.put(
            url,
            data,
            format="json",
        )

        self.assertEqual(
            response.status_code,
            403,
        )

        self.other_article.refresh_from_db()

        self.assertEqual(
            self.other_article.title,
            "Unrelated Article",
        )

    @patch("news.views.requests.post")
    @patch("news.views.send_mail")
    def test_editor_can_approve_article(
        self,
        mock_send_mail,
        mock_post,
    ):
        """Editors should be able to approve pending articles."""

        self.client.force_login(self.editor)

        url = reverse(
            "approve_article",
            args=[self.pending_article.id],
        )

        response = self.client.post(url)

        self.assertEqual(
            response.status_code,
            302,
        )

        self.pending_article.refresh_from_db()

        self.assertTrue(
            self.pending_article.approved
        )

        mock_post.assert_called_once()

        self.assertEqual(
            mock_post.call_args.kwargs["json"]["id"],
            self.pending_article.id,
        )

        self.assertTrue(
            mock_post.call_args.kwargs["json"]["approved"]
        )


    def test_reader_cannot_approve_article(self):
        """Readers should not be able to approve articles."""

        self.client.force_login(self.reader)

        url = reverse(
            "approve_article",
            args=[self.pending_article.id],
        )

        response = self.client.post(url)

        self.assertEqual(
            response.status_code,
            302,
        )

        self.pending_article.refresh_from_db()

        self.assertFalse(
            self.pending_article.approved
        )


    def test_editor_can_delete_article_through_api(self):
        """Editors should be able to delete articles."""

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Token {self.editor_token.key}"
        )

        article = Article.objects.create(
            title="Article To Delete",
            content="This article will be deleted by an editor.",
            author=self.journalist,
            publisher=self.publisher,
            approved=True,
        )

        url = reverse(
            "api_article_detail",
            args=[article.id],
        )

        response = self.client.delete(url)

        self.assertEqual(
            response.status_code,
            204,
        )

        self.assertFalse(
            Article.objects.filter(
                id=article.id
            ).exists()
        )


    def test_reader_cannot_delete_article(self):
        """Readers should not be able to delete articles."""

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Token {self.reader_token.key}"
        )

        url = reverse(
            "api_article_detail",
            args=[self.approved_article.id],
        )

        response = self.client.delete(url)

        self.assertEqual(
            response.status_code,
            403,
        )

        self.assertTrue(
            Article.objects.filter(
                id=self.approved_article.id
            ).exists()
        )

    def test_journalist_can_create_newsletter(self):
        """Journalists should be able to create newsletters."""

        self.client.force_login(self.journalist)

        url = reverse("newsletter_create")

        data = {
            "title": "Journalist Newsletter",
            "description": "A test newsletter.",
            "articles": [self.approved_article.id],
        }

        response = self.client.post(
            url,
            data,
        )

        self.assertEqual(
            response.status_code,
            302,
        )

        self.assertTrue(
            Newsletter.objects.filter(
                title="Journalist Newsletter"
            ).exists()
        )


    def test_editor_can_create_newsletter(self):
        """Editors should be able to create newsletters."""

        self.client.force_login(self.editor)

        url = reverse("newsletter_create")

        data = {
            "title": "Editor Newsletter",
            "description": "Created by an editor.",
            "articles": [self.approved_article.id],
        }

        response = self.client.post(
            url,
            data,
        )

        self.assertEqual(
            response.status_code,
            302,
        )

        newsletter = Newsletter.objects.get(
            title="Editor Newsletter"
        )

        self.assertEqual(
            newsletter.author,
            self.editor,
        )


    def test_reader_cannot_create_newsletter(self):
        """Readers should not be able to create newsletters."""

        self.client.force_login(self.reader)

        url = reverse("newsletter_create")

        data = {
            "title": "Reader Newsletter",
            "description": "This should not be created.",
            "articles": [self.approved_article.id],
        }

        response = self.client.post(
            url,
            data,
        )

        self.assertEqual(
            response.status_code,
            302,
        )

        self.assertFalse(
            Newsletter.objects.filter(
                title="Reader Newsletter"
            ).exists()
        )


    def test_journalist_can_edit_own_newsletter(self):
        """Journalists should be able to edit their own newsletters."""

        newsletter = Newsletter.objects.create(
            title="Original Newsletter",
            description="Original description.",
            author=self.journalist,
        )

        newsletter.articles.add(
            self.approved_article
        )

        self.client.force_login(self.journalist)

        url = reverse(
            "newsletter_update",
            args=[newsletter.id],
        )

        data = {
            "title": "Updated Newsletter",
            "description": "Updated description.",
            "articles": [self.approved_article.id],
        }

        response = self.client.post(
            url,
            data,
        )

        self.assertEqual(
            response.status_code,
            302,
        )

        newsletter.refresh_from_db()

        self.assertEqual(
            newsletter.title,
            "Updated Newsletter",
        )


    def test_journalist_cannot_edit_another_newsletter(self):
        """Journalists should not edit another user's newsletter."""

        newsletter = Newsletter.objects.create(
            title="Other Newsletter",
            description="Owned by another journalist.",
            author=self.other_journalist,
        )

        self.client.force_login(self.journalist)

        url = reverse(
            "newsletter_update",
            args=[newsletter.id],
        )

        data = {
            "title": "Unauthorised Edit",
            "description": "This should not be saved.",
            "articles": [self.approved_article.id],
        }

        response = self.client.post(
            url,
            data,
        )

        self.assertEqual(
            response.status_code,
            302,
        )

        newsletter.refresh_from_db()

        self.assertEqual(
            newsletter.title,
            "Other Newsletter",
        )


    def test_editor_can_delete_newsletter(self):
        """Editors should be able to delete newsletters."""

        newsletter = Newsletter.objects.create(
            title="Newsletter To Delete",
            description="This will be removed.",
            author=self.journalist,
        )

        self.client.force_login(self.editor)

        url = reverse(
            "newsletter_delete",
            args=[newsletter.id],
        )

        response = self.client.post(url)

        self.assertEqual(
            response.status_code,
            302,
        )

        self.assertFalse(
            Newsletter.objects.filter(
                id=newsletter.id
            ).exists()
        )

    def test_approved_article_endpoint_accepts_post(self):
        """The approved article endpoint should accept POST requests."""

        url = reverse("api_approved_article")

        data = {
            "id": self.approved_article.id,
            "title": self.approved_article.title,
            "author": self.journalist.username,
            "publisher": self.publisher.name,
            "approved": True,
        }

        response = self.client.post(
            url,
            data,
            format="json",
        )

        self.assertEqual(
            response.status_code,
            201,
        )

        self.assertEqual(
            response.data["message"],
            "Approved article logged successfully.",
        )

        self.assertEqual(
            response.data["article"]["title"],
            self.approved_article.title,
        )


    def test_approved_article_endpoint_rejects_get(self):
        """The approved article endpoint should not allow GET requests."""

        url = reverse("api_approved_article")

        response = self.client.get(url)

        self.assertEqual(
            response.status_code,
            405,
        )