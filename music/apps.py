import logging

from django.apps import AppConfig
from django.conf import settings

logger = logging.getLogger(__name__)


class MusicConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "music"

    def ready(self):
        try:
            from allauth.socialaccount.models import SocialApp
            from django.contrib.sites.models import Site

            site = Site.objects.get_current()
            social_app, created = SocialApp.objects.get_or_create(
                provider="google",
                defaults={
                    "name": "Google",
                    "client_id": settings.GOOGLE_OAUTH_CLIENT_ID,
                    "secret": settings.GOOGLE_OAUTH_CLIENT_SECRET,
                },
            )
            updated = False
            if social_app.name != "Google":
                social_app.name = "Google"
                updated = True
            if settings.GOOGLE_OAUTH_CLIENT_ID and social_app.client_id != settings.GOOGLE_OAUTH_CLIENT_ID:
                social_app.client_id = settings.GOOGLE_OAUTH_CLIENT_ID
                updated = True
            if settings.GOOGLE_OAUTH_CLIENT_SECRET and social_app.secret != settings.GOOGLE_OAUTH_CLIENT_SECRET:
                social_app.secret = settings.GOOGLE_OAUTH_CLIENT_SECRET
                updated = True
            if updated:
                social_app.save()

            social_app.sites.add(site)
        except Exception as exc:
            logger.debug("Google SocialApp setup skipped: %s", exc)
