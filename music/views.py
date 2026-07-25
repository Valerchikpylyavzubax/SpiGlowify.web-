from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Avg, Count, Q, Value
from django.db.models.functions import Coalesce
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from .forms import (
    CommentForm,
    GenreForm,
    HighlightForm,
    PlaylistForm,
    ProfileSettingsForm,
    RatingForm,
    RegisterForm,
    ThreadCommentForm,
    ThreadForm,
    TrackForm,
)
from .models import (
    Album,
    Comment,
    DiscussionThread,
    Genre,
    Playlist,
    Profile,
    ThreadComment,
    Track,
)


def home(request):
    if request.method == "POST":
        if request.user.is_superuser and "genre_submit" in request.POST:
            genre_form = GenreForm(request.POST)
            if genre_form.is_valid():
                genre_form.save()
                return redirect("home")
        elif request.user.is_authenticated and "favorite_home_submit" in request.POST:
            track = Track.objects.filter(id=request.POST.get("track_id")).first()
            if track:
                liked_playlist, _ = Playlist.objects.get_or_create(
                    user=request.user,
                    is_favorites=True,
                    defaults={"title": "Liked Songs", "description": "Основний список вподобаних треків"},
                )
                liked_playlist.tracks.add(track)
            return redirect("home")
        elif request.user.is_authenticated and "playlist_home_submit" in request.POST:
            track = Track.objects.filter(id=request.POST.get("track_id")).first()
            playlist = Playlist.objects.filter(
                id=request.POST.get("playlist_id"), user=request.user, is_favorites=False
            ).first()
            if track and playlist:
                playlist.tracks.add(track)
            return redirect("home")

    genre_form = GenreForm()

    search_query = request.GET.get("q", "").strip()
    selected_genre = request.GET.get("genre", "").strip()
    selected_sort = request.GET.get("sort", "rating").strip() or "rating"

    tracks_qs = (
        Track.objects.select_related("author", "album")
        .prefetch_related("genres")
        .annotate(avg_score=Coalesce(Avg("ratings__score"), Value(0.0)))
    )
    if search_query:
        tracks_qs = tracks_qs.filter(
            Q(title__icontains=search_query)
            | Q(artist__icontains=search_query)
            | Q(genres__name__icontains=search_query)
        )
    if selected_genre:
        tracks_qs = tracks_qs.filter(genres__name=selected_genre)

    if selected_sort == "new":
        tracks_qs = tracks_qs.order_by("-created_at")
    else:
        selected_sort = "rating"
        tracks_qs = tracks_qs.order_by("-avg_score", "-created_at")

    tracks = tracks_qs.distinct()[:30]
    albums = Album.objects.prefetch_related("genres").order_by("-created_at")[:6]
    playlists = Playlist.objects.order_by("-created_at")[:6]
    latest_comments = Comment.objects.select_related("user", "track").order_by("-created_at")[:10]
    genres = Genre.objects.order_by("name")
    user_playlists = Playlist.objects.none()
    if request.user.is_authenticated:
        user_playlists = Playlist.objects.filter(user=request.user, is_favorites=False).order_by("title")

    return render(
        request,
        "music/home.html",
        {
            "tracks": tracks,
            "albums": albums,
            "playlists": playlists,
            "latest_comments": latest_comments,
            "genres": genres,
            "genre_form": genre_form,
            "user_playlists": user_playlists,
            "search_query": search_query,
            "selected_genre": selected_genre,
            "selected_sort": selected_sort,
        },
    )


def track_detail(request, track_id):
    track = get_object_or_404(
        Track.objects.select_related("author", "album").prefetch_related("genres"),
        pk=track_id,
    )
    comment_form = CommentForm()
    highlight_form = HighlightForm()
    rating_form = RatingForm()
    user_playlists = Playlist.objects.none()
    
    # Format genres as comma-separated string
    genres = list(track.genres.all())
    track_genres = ", ".join([g.name for g in genres]) if genres else "не вказано"
    
    if request.user.is_authenticated:
        user_playlists = Playlist.objects.filter(user=request.user, is_favorites=False).order_by("title")

    if request.method == "POST" and request.user.is_authenticated:
        if "comment_submit" in request.POST:
            comment_form = CommentForm(request.POST)
            if comment_form.is_valid():
                comment = comment_form.save(commit=False)
                comment.track = track
                comment.user = request.user
                comment.save()
                return redirect(reverse("track_detail", args=[track_id]))
        elif "highlight_submit" in request.POST:
            highlight_form = HighlightForm(request.POST)
            if highlight_form.is_valid():
                highlight = highlight_form.save(commit=False)
                highlight.track = track
                highlight.user = request.user
                highlight.save()
                return redirect(reverse("track_detail", args=[track_id]))
        elif "rating_submit" in request.POST:
            rating_form = RatingForm(request.POST)
            if rating_form.is_valid():
                track.ratings.update_or_create(user=request.user, defaults={"score": rating_form.cleaned_data["score"]})
                return redirect(reverse("track_detail", args=[track_id]))
        elif "favorite_submit" in request.POST:
            liked_playlist, _ = Playlist.objects.get_or_create(
                user=request.user,
                is_favorites=True,
                defaults={"title": "Liked Songs", "description": "Основний список вподобаних треків"},
            )
            liked_playlist.tracks.add(track)
            return redirect(reverse("track_detail", args=[track_id]))
        elif "playlist_submit" in request.POST:
            playlist_id = request.POST.get("playlist_id")
            playlist = Playlist.objects.filter(id=playlist_id, user=request.user, is_favorites=False).first()
            if playlist:
                playlist.tracks.add(track)
            return redirect(reverse("track_detail", args=[track_id]))
    return render(
        request,
        "music/track_detail.html",
        {
            "track": track,
            "track_genres": track_genres,
            "comment_form": comment_form,
            "highlight_form": highlight_form,
            "rating_form": rating_form,
            "user_playlists": user_playlists,
        },
    )


@login_required
def playlist_create(request):
    form = PlaylistForm(request.POST or None)
    form.fields["tracks"].queryset = Track.objects.all()
    if request.method == "POST" and form.is_valid():
        playlist = form.save(commit=False)
        playlist.user = request.user
        playlist.save()
        form.save_m2m()
        return redirect("playlist_detail", playlist_id=playlist.id)
    return render(request, "music/playlist_form.html", {"form": form, "mode": "create"})


@login_required
def track_create(request):
    form = TrackForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        track = form.save(commit=False)
        track.author = request.user
        track.save()
        form.save_m2m()
        return redirect("track_detail", track_id=track.id)
    return render(request, "music/track_form.html", {"form": form})


@login_required
def playlist_list(request):
    playlists = (
        Playlist.objects.filter(user=request.user, is_favorites=False)
        .prefetch_related("tracks", "tracks__genres")
        .order_by("-created_at")
    )
    liked_playlist = Playlist.objects.filter(user=request.user, is_favorites=True).prefetch_related("tracks").first()
    return render(
        request,
        "music/playlist_list.html",
        {"playlists": playlists, "liked_playlist": liked_playlist},
    )


@login_required
def playlist_edit(request, playlist_id):
    playlist = get_object_or_404(Playlist, id=playlist_id, user=request.user, is_favorites=False)
    form = PlaylistForm(request.POST or None, instance=playlist)
    form.fields["tracks"].queryset = Track.objects.all()
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("playlist_detail", playlist_id=playlist.id)
    return render(request, "music/playlist_form.html", {"form": form, "playlist": playlist, "mode": "edit"})


@login_required
def playlist_delete(request, playlist_id):
    playlist = get_object_or_404(Playlist, id=playlist_id, user=request.user, is_favorites=False)
    if request.method == "POST":
        playlist.delete()
        return redirect("playlist_list")
    return redirect("playlist_detail", playlist_id=playlist.id)


def album_list(request):
    albums = Album.objects.prefetch_related("genres").order_by("-created_at")
    # Format genres for each album
    for album in albums:
        album.formatted_genres = ", ".join([g.name for g in album.genres.all()]) if album.genres.exists() else "не вказано"
    return render(request, "music/album_list.html", {"albums": albums})


def album_detail(request, album_id):
    album = get_object_or_404(Album.objects.prefetch_related("genres", "tracks__genres"), pk=album_id)
    # Format genres for album
    album.formatted_genres = ", ".join([g.name for g in album.genres.all()]) if album.genres.exists() else "не вказано"
    return render(request, "music/album_detail.html", {"album": album})


def discussion_list(request):
    search_query = request.GET.get("q", "").strip()
    sort = request.GET.get("sort", "hot").strip()

    threads = DiscussionThread.objects.select_related("author").annotate(comment_count=Count("comments"))
    if search_query:
        threads = threads.filter(
            Q(title__icontains=search_query)
            | Q(body__icontains=search_query)
            | Q(author__username__icontains=search_query)
        )

    if sort == "new":
        threads = threads.order_by("-created_at")
    elif sort == "active":
        threads = threads.order_by("-comment_count", "-updated_at")
    else:
        threads = threads.order_by("-comment_count", "-created_at")

    return render(
        request,
        "music/discussion_list.html",
        {
            "threads": threads[:30],
            "search_query": search_query,
            "selected_sort": sort,
        },
    )


def discussion_detail(request, thread_id):
    thread = get_object_or_404(
        DiscussionThread.objects.select_related("author").prefetch_related("comments__user"),
        pk=thread_id,
    )
    comment_form = ThreadCommentForm()

    if request.method == "POST" and request.user.is_authenticated:
        comment_form = ThreadCommentForm(request.POST)
        if comment_form.is_valid():
            comment = comment_form.save(commit=False)
            comment.thread = thread
            comment.user = request.user
            comment.save()
            return redirect(reverse("discussion_detail", args=[thread_id]))

    return render(
        request,
        "music/discussion_detail.html",
        {
            "thread": thread,
            "comment_form": comment_form,
        },
    )


@login_required
def discussion_create(request):
    form = ThreadForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        thread = form.save(commit=False)
        thread.author = request.user
        thread.save()
        return redirect("discussion_detail", thread_id=thread.id)
    return render(request, "music/discussion_form.html", {"form": form})


@login_required
def profile(request):
    username = request.GET.get("user")
    if username:
        profile_user = get_object_or_404(User, username=username)
    else:
        profile_user = request.user

    user_profile, _ = Profile.objects.get_or_create(user=request.user)
    profile_user_profile, _ = Profile.objects.get_or_create(user=profile_user)

    liked_playlist = Playlist.objects.filter(user=profile_user, is_favorites=True).prefetch_related("tracks").first()
    playlists = Playlist.objects.filter(user=profile_user, is_favorites=False).prefetch_related("tracks").order_by("-created_at")

    top_tracks = (
        Track.objects.filter(author=profile_user)
        .annotate(avg_score=Avg("ratings__score"))
        .order_by("-avg_score")[:5]
    )

    following_list = profile_user_profile.following.all()
    followers_count = profile_user_profile.followers.count()
    following_count = following_list.count()

    is_following = False
    if profile_user != request.user:
        is_following = profile_user_profile in user_profile.following.all()

    return render(
        request,
        "music/profile.html",
        {
            "profile_user": profile_user,
            "user_profile": profile_user_profile,
            "liked_playlist": liked_playlist,
            "playlists": playlists,
            "top_tracks": top_tracks,
            "following_list": following_list,
            "followers_count": followers_count,
            "following_count": following_count,
            "is_following": is_following,
        },
    )


@login_required
def profile_edit(request):
    profile = request.user.profile
    form = ProfileSettingsForm(request.POST or None, request.FILES or None, instance=profile)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("profile")
    return render(request, "music/profile_edit.html", {"form": form, "profile": profile})


@login_required
def follow_user(request, username):
    target_user = get_object_or_404(User, username=username)
    if target_user != request.user:
        target_profile, _ = Profile.objects.get_or_create(user=target_user)
        my_profile, _ = Profile.objects.get_or_create(user=request.user)
        if target_profile in my_profile.following.all():
            my_profile.following.remove(target_profile)
        else:
            my_profile.following.add(target_profile)
    return redirect(request.META.get('HTTP_REFERER', 'profile'))

@login_required
def playlist_detail(request, playlist_id):
    playlist = get_object_or_404(
        Playlist.objects.select_related("user").prefetch_related("tracks__genres"),
        id=playlist_id,
        user=request.user,
    )
    if request.method == "POST" and not playlist.is_favorites:
        if "remove_track_submit" in request.POST:
            track = Track.objects.filter(id=request.POST.get("track_id")).first()
            if track:
                playlist.tracks.remove(track)
        elif "add_track_submit" in request.POST:
            track = Track.objects.filter(id=request.POST.get("track_id")).first()
            if track:
                playlist.tracks.add(track)
        return redirect("playlist_detail", playlist_id=playlist.id)

    available_tracks = Track.objects.exclude(playlists=playlist).prefetch_related("genres").order_by("-created_at")[:50]
    return render(
        request,
        "music/playlist_detail.html",
        {"playlist": playlist, "available_tracks": available_tracks},
    )


def register(request):
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("login")
    return render(request, "registration/register.html", {"form": form})
