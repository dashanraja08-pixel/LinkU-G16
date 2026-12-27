"""
Tests for the Discover page (Filtering card).

Run with:  python manage.py test matching

Django creates a temporary empty test database, runs every test_... method,
then deletes it. The real db.sqlite3 is never touched.
"""
import re
from urllib.parse import parse_qs

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Block, Interest, MatchingProfile
from .services import get_discoverable_profiles

User = get_user_model()


class DiscoverTestBase(TestCase):
    """Shared setup: one logged-in student ('me') and a few interests."""

    def setUp(self):
        self.chess = Interest.objects.create(name="Chess")
        self.music = Interest.objects.create(name="Music")
        self.art = Interest.objects.create(name="Art")
        self.me = self.make_student("me", interests=[self.chess])

    def make_student(self, username, category="dating", interests=None, visible=True):
        """Create a user with a matching profile. student_id must be unique."""
        user = User.objects.create_user(
            username=username,
            password="test-pass-123",
            student_id=f"S{User.objects.count() + 1:04d}",
        )
        profile = MatchingProfile.objects.create(
            user=user, category=category, is_visible=visible
        )
        profile.interests.set(interests if interests is not None else [self.chess])
        return user

    def visible_usernames(self, category="dating", interest_ids=None):
        """Usernames 'me' would see in Discover."""
        profiles = get_discoverable_profiles(self.me, category, interest_ids)
        return [p.user.username for p in profiles]


class DiscoverRulesTests(DiscoverTestBase):
    """The rules in services.get_discoverable_profiles()."""

    def test_other_students_are_shown(self):
        self.make_student("ali")
        self.assertEqual(self.visible_usernames(), ["ali"])

    def test_own_profile_is_excluded(self):
        self.assertNotIn("me", self.visible_usernames())

    def test_hidden_profiles_are_excluded(self):
        self.make_student("hidden", visible=False)
        self.assertNotIn("hidden", self.visible_usernames())

    def test_profiles_without_interests_are_excluded(self):
        self.make_student("empty", interests=[])
        self.assertNotIn("empty", self.visible_usernames())

    def test_user_i_blocked_is_excluded(self):
        bob = self.make_student("bob")
        Block.objects.create(blocker=self.me, blocked=bob)
        self.assertNotIn("bob", self.visible_usernames())

    def test_user_who_blocked_me_is_excluded(self):
        carol = self.make_student("carol")
        Block.objects.create(blocker=carol, blocked=self.me)
        self.assertNotIn("carol", self.visible_usernames())

    def test_block_between_other_users_does_not_affect_me(self):
        dan = self.make_student("dan")
        eve = self.make_student("eve")
        Block.objects.create(blocker=dan, blocked=eve)
        self.assertCountEqual(self.visible_usernames(), ["dan", "eve"])

    def test_only_selected_category_is_shown(self):
        self.make_student("dater", category="dating")
        self.make_student("gamer", category="gaming")
        self.assertEqual(self.visible_usernames("dating"), ["dater"])
        self.assertEqual(self.visible_usernames("gaming"), ["gamer"])


class InterestFilterTests(DiscoverTestBase):
    """The optional interest filter."""

    def setUp(self):
        super().setUp()
        self.make_student("chessfan", interests=[self.chess])
        self.make_student("musicfan", interests=[self.music])
        self.make_student("bothfan", interests=[self.chess, self.music])

    def test_no_filter_shows_everyone(self):
        self.assertCountEqual(self.visible_usernames(), ["chessfan", "musicfan", "bothfan"])

    def test_filter_by_one_interest(self):
        self.assertCountEqual(
            self.visible_usernames(interest_ids=[self.music.id]), ["musicfan", "bothfan"]
        )

    def test_filter_by_several_interests_matches_any_without_duplicates(self):
        names = self.visible_usernames(interest_ids=[self.chess.id, self.music.id])
        # bothfan has BOTH interests but must appear only once (.distinct())
        self.assertCountEqual(names, ["chessfan", "musicfan", "bothfan"])

    def test_filter_with_no_matches_is_empty(self):
        self.assertEqual(self.visible_usernames(interest_ids=[self.art.id]), [])

    def test_filter_still_respects_blocking(self):
        bothfan = User.objects.get(username="bothfan")
        Block.objects.create(blocker=self.me, blocked=bothfan)
        self.assertNotIn("bothfan", self.visible_usernames(interest_ids=[self.chess.id]))


class DiscoverViewTests(DiscoverTestBase):
    """The /matching/ page itself, loaded through Django's test Client."""

    def setUp(self):
        super().setUp()
        self.url = reverse("matching:discover")
        self.make_student("chessfan", interests=[self.chess])
        self.make_student("musicfan", interests=[self.music])
        self.client.force_login(self.me)

    def shown(self, response):
        return [p.user.username for p in response.context["profiles"]]

    def test_login_required(self):
        self.client.logout()
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response.url)

    def test_page_loads_and_defaults_to_dating(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["current_category"], "dating")

    def test_invalid_category_falls_back_to_dating(self):
        response = self.client.get(self.url, {"category": "xyz"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["current_category"], "dating")

    def test_interest_filter_from_url(self):
        response = self.client.get(self.url, {"interest": self.music.id})
        self.assertEqual(self.shown(response), ["musicfan"])
        self.assertEqual(response.context["selected_interest_ids"], [self.music.id])

    def test_bad_interest_values_are_ignored(self):
        response = self.client.get(self.url, {"interest": ["abc", "99999"]})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["selected_interest_ids"], [])
        self.assertCountEqual(self.shown(response), ["chessfan", "musicfan"])

    def test_category_tabs_keep_selected_interests(self):
        response = self.client.get(self.url, {"interest": self.chess.id})
        html = response.content.decode()
        # Find the Gaming tab's link and read its URL parameters (order does not matter)
        gaming_link = re.search(r'href="\?([^"]*category=gaming[^"]*)"', html)
        self.assertIsNotNone(gaming_link, "Gaming tab link not found")
        params = parse_qs(gaming_link.group(1).replace("&amp;", "&"))
        self.assertEqual(params["category"], ["gaming"])
        self.assertEqual(params["interest"], [str(self.chess.id)])

    def test_empty_filter_shows_message(self):
        response = self.client.get(self.url, {"interest": self.art.id})
        self.assertContains(response, "No matches for these interests")
