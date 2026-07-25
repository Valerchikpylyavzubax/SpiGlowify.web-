from django.contrib import admin

from .models import Album, ClassicVote, Comment, Genre, Highlight, Playlist, Rating, Track


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ("name", "created_at")
    search_fields = ("name",)


@admin.register(Album)
class AlbumAdmin(admin.ModelAdmin):
    list_display = ("title", "created_at")
    search_fields = ("title",)
    filter_horizontal = ("genres",)


@admin.register(Track)
class TrackAdmin(admin.ModelAdmin):
    list_display = ("title", "artist", "author", "created_at")
    search_fields = ("title", "artist")
    list_filter = ("album", "genres")
    filter_horizontal = ("genres",)


@admin.register(Highlight)
class HighlightAdmin(admin.ModelAdmin):
    list_display = ("track", "user", "timestamp", "created_at")


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("track", "user", "created_at")


@admin.register(Rating)
class RatingAdmin(admin.ModelAdmin):
    list_display = ("track", "user", "score", "created_at")


@admin.register(ClassicVote)
class ClassicVoteAdmin(admin.ModelAdmin):
    list_display = ("track", "user", "is_classic", "created_at")


@admin.register(Playlist)
class PlaylistAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "created_at")
    filter_horizontal = ("tracks",)
