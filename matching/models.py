from django.conf import settings
from django.db import models
from django.db.models import F, Q


class Interest(models.Model):
    """A hobby or interest a student can pick, e.g. 'Coding' or 'Badminton'."""
    name = models.CharField(max_length=50, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class MatchingProfile(models.Model):
    """Extra matching information for a user. Kept in the matching app
    so we don't have to change the accounts.User model."""

    class Category(models.TextChoices):
        DATING = "dating", "Dating"
        STUDYING = "studying", "Study"
        GAMING = "gaming", "Gaming"
        ACTIVITIES = "activities", "Activities"

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="matching_profile",
    )
    category = models.CharField(
        max_length=20,
        choices=Category.choices,
        default=Category.DATING,
    )
    interests = models.ManyToManyField(Interest, blank=True, related_name="profiles")
    is_visible = models.BooleanField(
        default=True,
        help_text="If unticked, this user does not appear in Discover.",
    )
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} – {self.get_category_display()}"


class Like(models.Model):
    """One user's decision about another user: Like or Pass."""

    class Action(models.TextChoices):
        LIKE = "like", "Like"
        PASS = "pass", "Pass"

    from_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="likes_sent",
    )
    to_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="likes_received",
    )
    action = models.CharField(max_length=4, choices=Action.choices)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            # A user can only have ONE decision about another user
            models.UniqueConstraint(
                fields=["from_user", "to_user"], name="unique_like_per_pair"
            ),
            # A user cannot like themselves
            models.CheckConstraint(
                condition=~Q(from_user=F("to_user")), name="like_not_self"
            ),
        ]

    def __str__(self):
        return f"{self.from_user.username} → {self.to_user.username} ({self.action})"


class Match(models.Model):
    """Created when two users have liked each other.
    user1 always has the smaller id, so the same pair can never be stored twice."""

    user1 = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="matches_as_user1",
    )
    user2 = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="matches_as_user2",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    unmatched_at = models.DateTimeField(null=True, blank=True)
    unmatched_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="+",
    )

    class Meta:
        verbose_name_plural = "matches"
        constraints = [
            models.UniqueConstraint(fields=["user1", "user2"], name="unique_match_pair"),
            models.CheckConstraint(
                condition=Q(user1__lt=F("user2")), name="match_user1_lt_user2"
            ),
        ]

    def save(self, *args, **kwargs):
        # Always store the smaller id as user1
        if self.user1_id and self.user2_id and self.user1_id > self.user2_id:
            self.user1, self.user2 = self.user2, self.user1
        super().save(*args, **kwargs)

    def other_user(self, user):
        """Return the person this user matched with."""
        return self.user2 if self.user1_id == user.id else self.user1

    def __str__(self):
        status = "active" if self.is_active else "unmatched"
        return f"{self.user1.username} ♥ {self.user2.username} ({status})"


class Block(models.Model):
    """blocker has blocked blocked. Neither will see the other in Discover."""

    blocker = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="blocks_made",
    )
    blocked = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="blocked_by",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["blocker", "blocked"], name="unique_block_pair"),
            models.CheckConstraint(
                condition=~Q(blocker=F("blocked")), name="block_not_self"
            ),
        ]

    def __str__(self):
        return f"{self.blocker.username} blocked {self.blocked.username}"