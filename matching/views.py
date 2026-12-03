from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .forms import MatchingProfileForm
from .models import MatchingProfile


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

    profiles = (
        MatchingProfile.objects
        .filter(category=category, is_visible=True)
        .exclude(user=request.user)
        .select_related("user")
        .prefetch_related("interests")
    )

    categories = [
        (value, label, CATEGORY_ICONS[value])
        for value, label in MatchingProfile.Category.choices
    ]

    return render(request, "matching/discover.html", {
        "profiles": profiles,
        "categories": categories,
        "current_category": category,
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