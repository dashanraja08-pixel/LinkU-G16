"""
Business logic for the matching app.

Views should stay short: they read the request and render a template.
The rules for *who* a student is allowed to see live here, so they can be
reused (e.g. by the compatibility ranking later) and tested on their own.
"""
from .models import Block, MatchingProfile


def get_blocked_user_ids(user):
    """Return the ids of everyone this user must not see.

    Blocking works BOTH ways:
      - people I have blocked
      - people who have blocked me
    """
    i_blocked = Block.objects.filter(blocker=user).values_list("blocked_id", flat=True)
    blocked_me = Block.objects.filter(blocked=user).values_list("blocker_id", flat=True)
    return set(i_blocked) | set(blocked_me)


def get_discoverable_profiles(user, category, interest_ids=None):
    """Return the profiles `user` may see in Discover for one category.

    Rules:
      1. only the chosen category
      2. only visible profiles (is_visible=True)
      3. never the user's own profile
      4. nobody blocked in either direction
      5. only profiles with at least one interest (skips empty, just-created profiles)
      6. optional interest filter: if interest_ids is given, keep profiles that
         share ANY of those interests
    """
    profiles = MatchingProfile.objects.all()
    if interest_ids:
        profiles = profiles.filter(interests__in=interest_ids)  # rule 6

    return (
        profiles
        .filter(category=category, is_visible=True)      # rules 1 + 2
        .exclude(user=user)                              # rule 3
        .exclude(user_id__in=get_blocked_user_ids(user)) # rule 4
        .filter(interests__isnull=False)                 # rule 5
        .distinct()          # rule 5 joins the interests table, so remove duplicate rows
        .select_related("user")          # fetch each profile's user in the same query
        .prefetch_related("interests")   # fetch all interests in one extra query
        .order_by("-updated_at")         # most recently updated first
    )
