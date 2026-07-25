from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Comment, DiscussionThread, Genre, Highlight, Playlist, Profile, Rating, ThreadComment, Track


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ["text"]
        widgets = {
            "text": forms.Textarea(attrs={"rows": 3, "placeholder": "Напиши свій коментар..."}),
        }


class HighlightForm(forms.ModelForm):
    class Meta:
        model = Highlight
        fields = ["timestamp", "note"]
        widgets = {
            "timestamp": forms.HiddenInput(),
            "note": forms.Textarea(attrs={"rows": 2, "placeholder": "Що тебе вразило в цій частині?"}),
        }


class RatingForm(forms.ModelForm):
    class Meta:
        model = Rating
        fields = ["score"]
        widgets = {
            "score": forms.NumberInput(
                attrs={"min": 0, "max": 100, "value": 75, "type": "range", "class": "rating-range", "step": 1}
            )
        }


class PlaylistForm(forms.ModelForm):
    class Meta:
        model = Playlist
        fields = ["title", "description", "tracks"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 2, "placeholder": "Опиши свій плейліст..."}),
            "tracks": forms.CheckboxSelectMultiple,
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields.pop("is_favorites", None)


class TrackForm(forms.ModelForm):
    class Meta:
        model = Track
        fields = ["title", "artist", "cover", "audio_file", "description", "story", "album", "genres"]
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "Назва треку"}),
            "artist": forms.TextInput(attrs={"placeholder": "Виконавець"}),
            "description": forms.Textarea(attrs={"rows": 3, "placeholder": "Короткий опис треку..."}),
            "story": forms.Textarea(attrs={"rows": 4, "placeholder": "Історія, настрій або контекст треку..."}),
            "genres": forms.CheckboxSelectMultiple,
        }


class ThreadCommentForm(forms.ModelForm):
    class Meta:
        model = ThreadComment
        fields = ["text"]
        widgets = {
            "text": forms.Textarea(attrs={"rows": 3, "placeholder": "Напиши коментар до теми..."}),
        }


class ThreadForm(forms.ModelForm):
    class Meta:
        model = DiscussionThread
        fields = ["title", "body"]
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "Заголовок обговорення..."}),
            "body": forms.Textarea(attrs={"rows": 6, "placeholder": "Опиши тему або питання, яке хочеш обговорити..."}),
        }


class GenreForm(forms.ModelForm):
    class Meta:
        model = Genre
        fields = ["name"]
        widgets = {"name": forms.TextInput(attrs={"placeholder": "Наприклад: Synthwave"})}


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]


class ProfileSettingsForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = [
            "avatar",
            "display_name",
            "bio",
            "location",
            "favorite_genre",
            "accent_color",
            "profile_theme",
        ]
        widgets = {
            "bio": forms.Textarea(attrs={"rows": 4, "placeholder": "Розкажи трохи про себе..."}),
            "display_name": forms.TextInput(attrs={"placeholder": "Псевдонім або назва профілю"}),
            "location": forms.TextInput(attrs={"placeholder": "Місто або країна"}),
            "favorite_genre": forms.TextInput(attrs={"placeholder": "Улюблений жанр"}),
            "accent_color": forms.TextInput(attrs={"type": "color"}),
        }
