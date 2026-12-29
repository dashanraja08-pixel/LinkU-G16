from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .forms import MatchingProfileForm
from .models import Interest, MatchingProfile
from .services import get_discoverable_profiles


CATEGORY_ICONS = {
    "dating": "💖",
    "studying": "📚",
    "gaming": "🎮",
    "activities": "🏸",
}


@login_required
def discover(request):
    category = request.GET.get("category", "dating")
    valid_categories = [value for value, label in MatchingProfile.Category.choices]
    if category not in valid_categories:
        category = "dating"

    # Interest filter: the URL can contain ?interest=3&interest=7 (one per ticked chip).
    # getlist() returns every value. We ignore anything that is not a number
    # (e.g. ?interest=abc) and any id that is not a real Interest.
    all_interests = Interest.objects.all()
    raw_ids = request.GET.getlist("interest")
    requested_ids = {int(value) for value in raw_ids if value.isdigit()}
    selected_interest_ids = [i.id for i in all_interests if i.id in requested_ids]

    profiles = get_discoverable_profiles(request.user, category, selected_interest_ids)

    categories = [
        (value, label, CATEGORY_ICONS[value])
        for value, label in MatchingProfile.Category.choices
    ]

    return render(request, "matching/discover.html", {
        "profiles": profiles,
        "categories": categories,
        "current_category": category,
        "all_interests": all_interests,
        "selected_interest_ids": selected_interest_ids,
        "active_page": "discover",
    })


@login_required
def edit_profile(request):
    profile, created = MatchingProfile.objects.get_or_create(user=request.user)

    if request.method == "POST":
        form = MatchingProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Your matching profile has been saved.")
            return redirect("matching:edit_profile")
    else:
        form = MatchingProfileForm(instance=profile)

    return render(request, "matching/edit_profile.html", {
        "form": form,
        "created": created,
        "active_page": "profile",
    })