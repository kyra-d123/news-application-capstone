from django.contrib.auth import views as auth_views
from django.urls import path

from rest_framework.authtoken.views import obtain_auth_token

from . import views


urlpatterns = [
    # General pages
    path(
        "",
        views.home,
        name="home",
    ),
    path(
        "register/",
        views.register,
        name="register",
    ),
    path(
        "login/",
        auth_views.LoginView.as_view(
            template_name="news/login.html"
        ),
        name="login",
    ),
    path(
        "logout/",
        auth_views.LogoutView.as_view(),
        name="logout",
    ),

    # Article website views
    path(
        "articles/create/",
        views.article_create,
        name="article_create",
    ),
    path(
        "articles/mine/",
        views.my_articles,
        name="my_articles",
    ),
    path(
        "articles/<int:article_id>/edit/",
        views.article_update,
        name="article_update",
    ),
    path(
        "articles/<int:article_id>/delete/",
        views.article_delete,
        name="article_delete",
    ),
    path(
        "articles/<int:article_id>/approve/",
        views.approve_article,
        name="approve_article",
    ),

    # Editor and subscription views
    path(
        "editor/",
        views.editor_dashboard,
        name="editor_dashboard",
    ),
    path(
        "subscriptions/",
        views.manage_subscriptions,
        name="subscriptions",
    ),

    # Newsletter views
    path(
        "newsletters/",
        views.newsletter_list,
        name="newsletter_list",
    ),
    path(
        "newsletters/create/",
        views.newsletter_create,
        name="newsletter_create",
    ),
    path(
        "newsletters/<int:newsletter_id>/edit/",
        views.newsletter_update,
        name="newsletter_update",
    ),
    path(
        "newsletters/<int:newsletter_id>/delete/",
        views.newsletter_delete,
        name="newsletter_delete",
    ),

    # REST API authentication
    path(
        "api/token/",
        obtain_auth_token,
        name="api_token",
    ),

    # REST API article endpoints
    path(
        "api/articles/subscribed/",
        views.api_subscribed_articles,
        name="api_subscribed_articles",
    ),
    path(
        "api/articles/",
        views.api_article_list,
        name="api_article_list",
    ),
    path(
        "api/articles/<int:article_id>/",
        views.api_article_detail,
        name="api_article_detail",
    ),

    # Approved article integration endpoint
    path(
        "api/approved/",
        views.api_approved_article,
        name="api_approved_article",
    ),
]