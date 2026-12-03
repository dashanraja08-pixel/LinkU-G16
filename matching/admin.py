from django.contrib import admin
from .models import Interest, MatchingProfile, Like, Match, Block


@admin.register(Interest)
class InterestAdmin(admin.ModelAdmin):
    search_fields = ["name"]


@admin.register(MatchingProfile)
class MatchingProfileAdmin(admin.ModelAdmin):
    list_display = ["user", "category", "is_visible", "updated_at"]
    list_filter = ["category", "is_visible"]
    filter_horizontal = ["interests"]


@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display = ["from_user", "to_user", "action", "created_at"]
    list_filter = ["action"]


@admin.register(Match)
class MatchAdmin(admin.ModelAdmin):
    list_display = ["user1", "user2", "is_active", "created_at", "unmatched_at"]
    list_filter = ["is_active"]


@admin.register(Block)
class BlockAdmin(admin.ModelAdmin):
    list_display = ["blocker", "blocked", "created_at"]
