from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Profile


class ProfileCustomizationTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="tester", password="12345678")
        self.client.force_login(self.user)

    def test_profile_edit_view_saves_custom_fields(self):
        response = self.client.post(
            reverse("profile_edit"),
            {
                "display_name": "Moonie",
                "bio": "Love synthwave",
                "location": "Kyiv",
                "favorite_genre": "Synthwave",
                "accent_color": "#ff5ca8",
                "profile_theme": "aurora",
            },
        )

        self.assertEqual(response.status_code, 302)
        profile = Profile.objects.get(user=self.user)
        self.assertEqual(profile.display_name, "Moonie")
        self.assertEqual(profile.bio, "Love synthwave")
        self.assertEqual(profile.location, "Kyiv")
        self.assertEqual(profile.favorite_genre, "Synthwave")
        self.assertEqual(profile.accent_color, "#ff5ca8")
        self.assertEqual(profile.profile_theme, "aurora")

    def test_profile_page_renders_custom_bio_and_theme_values(self):
        profile = self.user.profile
        profile.bio = "Love synthwave and neon skies"
        profile.accent_color = "#7b5cff"
        profile.profile_theme = "violet"
        profile.save()

        response = self.client.get(reverse("profile"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Love synthwave and neon skies")
        self.assertContains(response, "#7b5cff")
        self.assertContains(response, "violet")
