from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("register/", views.register, name="register"),
    path("profile/", views.profile, name="profile"),
    path("profile/edit/", views.profile_edit, name="profile_edit"),
    path("track/new/", views.track_create, name="track_create"),
    path("track/<int:track_id>/", views.track_detail, name="track_detail"),
    path("playlists/", views.playlist_list, name="playlist_list"),
    path("playlist/new/", views.playlist_create, name="playlist_create"),
    path("playlist/<int:playlist_id>/edit/", views.playlist_edit, name="playlist_edit"),
    path("playlist/<int:playlist_id>/delete/", views.playlist_delete, name="playlist_delete"),
    path("playlist/<int:playlist_id>/", views.playlist_detail, name="playlist_detail"),
    path("albums/", views.album_list, name="album_list"),
    path("albums/<int:album_id>/", views.album_detail, name="album_detail"),
    path("discussions/", views.discussion_list, name="discussion_list"),
    path("discussions/new/", views.discussion_create, name="discussion_create"),
    path("discussions/<int:thread_id>/", views.discussion_detail, name="discussion_detail"),
    path("follow/<str:username>/", views.follow_user, name="follow_user"),
]
