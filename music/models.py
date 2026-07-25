from django.contrib.auth.models import User
from django.db import models
from django.db.models import Avg
from django.db.models.signals import post_save
from django.dispatch import receiver


class Genre(models.Model):
    name = models.CharField(max_length=80, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("name",)

    def __str__(self):
        return self.name


class Album(models.Model):
    title = models.CharField(max_length=200)
    cover = models.ImageField(upload_to="album_covers/", blank=True, null=True)
    description = models.TextField(blank=True)
    genres = models.ManyToManyField(Genre, related_name="albums", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def average_score(self):
        track_items = list(self.tracks.prefetch_related("ratings").all())
        if not track_items:
            return 0
        values = [track.average_score() for track in track_items]
        if not values:
            return 0
        return round(sum(values) / len(values), 1)

    def is_genre_peak(self):
        return self.average_score() >= 90

    def __str__(self):
        return self.title


class Track(models.Model):
    title = models.CharField(max_length=200)
    artist = models.CharField(max_length=200)
    cover = models.ImageField(upload_to="track_covers/", blank=True, null=True)
    audio_file = models.FileField(upload_to="tracks/")
    description = models.TextField(blank=True)
    story = models.TextField(blank=True)
    album = models.ForeignKey(Album, on_delete=models.SET_NULL, blank=True, null=True, related_name="tracks")
    genres = models.ManyToManyField(Genre, related_name="tracks", blank=True)
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name="tracks")
    created_at = models.DateTimeField(auto_now_add=True)

    def average_score(self):
        result = self.ratings.aggregate(avg_score=Avg("score"))
        return round(result["avg_score"] or 0, 1)

    def classic_votes(self):
        return self.classic_votes_relation.filter(is_classic=True).count()

    def __str__(self):
        return f"{self.title} — {self.artist}"


class Highlight(models.Model):
    track = models.ForeignKey(Track, on_delete=models.CASCADE, related_name="highlights")
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    timestamp = models.CharField(max_length=20, blank=True)
    note = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Highlight on {self.track} by {self.user}"


class Comment(models.Model):
    track = models.ForeignKey(Track, on_delete=models.CASCADE, related_name="comments")
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Comment on {self.track} by {self.user}"


class DiscussionThread(models.Model):
    title = models.CharField(max_length=220)
    body = models.TextField()
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name="discussion_threads")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title

    def comment_count(self):
        return self.comments.count()


class ThreadComment(models.Model):
    thread = models.ForeignKey(DiscussionThread, on_delete=models.CASCADE, related_name="comments")
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"Comment on {self.thread} by {self.user}"


class Rating(models.Model):
    track = models.ForeignKey(Track, on_delete=models.CASCADE, related_name="ratings")
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    score = models.PositiveSmallIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("track", "user")

    def __str__(self):
        return f"{self.score} for {self.track}"


class ClassicVote(models.Model):
    track = models.ForeignKey(Track, on_delete=models.CASCADE, related_name="classic_votes_relation")
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    is_classic = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("track", "user")

    def __str__(self):
        return f"Classic vote {self.is_classic} by {self.user}"


class Playlist(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="playlists")
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    tracks = models.ManyToManyField(Track, related_name="playlists", blank=True)
    is_favorites = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "is_favorites"],
                condition=models.Q(is_favorites=True),
                name="unique_favorites_playlist_per_user",
            )
        ]

    def __str__(self):
        return f"{self.title} — {self.user.username}"


class Profile(models.Model):
    PROFILE_THEMES = [
        ("aurora", "Aurora"),
        ("sunset", "Sunset"),
        ("midnight", "Midnight"),
        ("violet", "Violet"),
        ("ocean", "Ocean"),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    avatar = models.ImageField(upload_to="profile_avatars/", blank=True, null=True)
    display_name = models.CharField(max_length=80, blank=True)
    bio = models.TextField(blank=True)
    location = models.CharField(max_length=80, blank=True)
    favorite_genre = models.CharField(max_length=80, blank=True)
    accent_color = models.CharField(max_length=7, default="#ff5ca8", blank=True)
    profile_theme = models.CharField(max_length=20, choices=PROFILE_THEMES, default="aurora")
    following = models.ManyToManyField(
        "self",
        symmetrical=False,
        related_name="followers",
        blank=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def display_name_or_username(self):
        return self.display_name or self.user.username

    def __str__(self):
        return self.user.username


@receiver(post_save, sender=User)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    Profile.objects.get_or_create(user=instance)
