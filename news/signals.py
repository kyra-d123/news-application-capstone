from django.contrib.auth.models import Group, Permission
from django.db.models.signals import post_migrate, post_save
from django.dispatch import receiver

from .models import CustomUser


@receiver(post_migrate)
def create_user_groups(sender, **kwargs):
    """Create user groups and assign the required permissions."""

    if sender.name != "news":
        return

    reader_group, _ = Group.objects.get_or_create(name="Reader")
    editor_group, _ = Group.objects.get_or_create(name="Editor")
    journalist_group, _ = Group.objects.get_or_create(name="Journalist")

    # Remove old permissions before assigning the correct ones.
    reader_group.permissions.clear()
    editor_group.permissions.clear()
    journalist_group.permissions.clear()

    article_permissions = Permission.objects.filter(
        content_type__app_label="news",
        content_type__model="article",
    )

    newsletter_permissions = Permission.objects.filter(
        content_type__app_label="news",
        content_type__model="newsletter",
    )

    # Reader: view only.
    reader_permissions = (
        article_permissions.filter(codename__startswith="view_")
        | newsletter_permissions.filter(codename__startswith="view_")
    )

    reader_group.permissions.set(reader_permissions)

    # Editor: view, change and delete.
    editor_permissions = (
        article_permissions.exclude(codename__startswith="add_")
        | newsletter_permissions.exclude(codename__startswith="add_")
    )

    editor_group.permissions.set(editor_permissions)

    # Journalist: create, view, update and delete.
    journalist_permissions = article_permissions | newsletter_permissions

    journalist_group.permissions.set(journalist_permissions)


@receiver(post_save, sender=CustomUser)
def assign_user_group(sender, instance, **kwargs):
    """Automatically assign users to a group based on their role."""

    role_groups = {
        "reader": "Reader",
        "editor": "Editor",
        "journalist": "Journalist",
    }

    group_name = role_groups.get(instance.role)

    if group_name:
        instance.groups.clear()

        group, _ = Group.objects.get_or_create(name=group_name)
        instance.groups.add(group)