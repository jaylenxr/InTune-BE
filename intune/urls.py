
from django.contrib import admin
from django.urls import include, path
from rest_framework import routers
from intuneapi.views import MediaView, MediaTypeView, MoodView, MediaMoodView, UserView, PlaylistView, PlaylistMediaView, register_user, check_user

router = routers.DefaultRouter(trailing_slash=False)
router.register(r'media', MediaView, 'media')
router.register(r'mediatypes', MediaTypeView, 'mediatype')
router.register(r'moods', MoodView, 'mood')
router.register(r'mediamoods', MediaMoodView, 'mediamood')
router.register(r'users', UserView, basename='user')
router.register(r'playlists', PlaylistView, 'playlist')
router.register(r'playlistmedia', PlaylistMediaView, 'playlistmedia')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('register', register_user),
    path('checkuser', check_user),
    path('', include(router.urls)),

]
