from rest_framework.viewsets import ViewSet
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework import serializers, status
from intuneapi.models import Playlist, PlaylistMedia, Media, User, Mood
from intuneapi.views.mood import MoodSerializer


class PlaylistView(ViewSet):
    def retrieve(self, request, pk=None):
        try:
            playlist = Playlist.objects.get(pk=pk)
            serializer = PlaylistSerializer(playlist)
            return Response(serializer.data)
        except Playlist.DoesNotExist:
            return Response({"message": "Playlist not found"}, status=status.HTTP_404_NOT_FOUND)

    def list(self, request):
        playlists = Playlist.objects.all()
        user_id = request.query_params.get('user_id')
        favorited_by = request.query_params.get('favorited_by')
        is_public = request.query_params.get('is_public')

        if user_id:
            playlists = playlists.filter(user_id=user_id)
        if favorited_by:
            playlists = playlists.filter(favorites__id=favorited_by)
        if is_public == 'true':
            playlists = playlists.filter(is_public=True)

        serializer = PlaylistSerializer(playlists, many=True)
        return Response(serializer.data)

    def create(self, request):
        user_id = request.data.get('user_id')
        if not user_id:
            return Response({'error': 'user_id is required'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_400_BAD_REQUEST)

        serializer = PlaylistSerializer(data=request.data)
        if serializer.is_valid():
            playlist = serializer.save(user=user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def update(self, request, pk=None):
        try:
            playlist = Playlist.objects.get(pk=pk)
            serializer = PlaylistSerializer(playlist, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Playlist.DoesNotExist:
            return Response({"message": "Playlist not found"}, status=status.HTTP_404_NOT_FOUND)

    def destroy(self, request, pk=None):
        try:
            playlist = Playlist.objects.get(pk=pk)
            playlist.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        except Playlist.DoesNotExist:
            return Response({"message": "Playlist not found"}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=True, methods=['post'])
    def add_media(self, request, pk=None):
        try:
            playlist = Playlist.objects.get(pk=pk)
            media = Media.objects.get(pk=request.data['media_id'])
            position = request.data.get('position', PlaylistMedia.objects.filter(playlist=playlist).count())
            playlist_media, created = PlaylistMedia.objects.get_or_create(
                playlist=playlist, media=media, defaults={'position': position}
            )
            if not created:
                return Response({"error": "Media already in playlist"}, status=status.HTTP_400_BAD_REQUEST)
            return Response(PlaylistMediaSerializer(playlist_media).data, status=status.HTTP_201_CREATED)
        except Playlist.DoesNotExist:
            return Response({"message": "Playlist not found"}, status=status.HTTP_404_NOT_FOUND)
        except Media.DoesNotExist:
            return Response({"message": "Media not found"}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=True, methods=['delete'])
    def remove_media(self, request, pk=None):
        media_id = request.data.get('media_id')
        if not media_id:
            return Response({"error": "media_id required"}, status=status.HTTP_400_BAD_REQUEST)
        try:
            playlist_media = PlaylistMedia.objects.get(playlist_id=pk, media_id=media_id)
            playlist_media.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        except PlaylistMedia.DoesNotExist:
            return Response({"message": "Media not found in playlist"}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=True, methods=['post'])
    def toggle_favorite(self, request, pk=None):
        try:
            playlist = Playlist.objects.get(pk=pk)
            user = User.objects.get(pk=request.data['user_id'])
            if user in playlist.favorites.all():
                playlist.favorites.remove(user)
            else:
                playlist.favorites.add(user)
            return Response(PlaylistSerializer(playlist).data)
        except Playlist.DoesNotExist:
            return Response({"message": "Playlist not found"}, status=status.HTTP_404_NOT_FOUND)
        except User.DoesNotExist:
            return Response({"message": "User not found"}, status=status.HTTP_404_NOT_FOUND)


class PlaylistSerializer(serializers.ModelSerializer):
    media_items = serializers.SerializerMethodField()
    moods = serializers.SerializerMethodField()
    moods_ids = serializers.PrimaryKeyRelatedField(
        many=True, queryset=Mood.objects.all(), write_only=True, required=False
    )
    favorites_count = serializers.SerializerMethodField()
    media_count = serializers.SerializerMethodField()

    class Meta:
        model = Playlist
        fields = (
            'id', 'user', 'name', 'description', 'is_public',
            'favorites_count', 'media_count', 'created_at', 'updated_at',
            'media_items', 'moods', 'moods_ids'
        )
        depth = 1

    def create(self, validated_data):
        moods_data = validated_data.pop('moods_ids', [])
        playlist = Playlist.objects.create(**validated_data)
        if moods_data:
            playlist.moods.set(moods_data)
        return playlist

    def update(self, instance, validated_data):
        moods_data = validated_data.pop('moods_ids', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        if moods_data is not None:
            instance.moods.set(moods_data)
        return instance

    def get_moods(self, obj):
        return MoodSerializer(obj.moods.all(), many=True).data

    def get_media_items(self, obj):
        return PlaylistMediaSerializer(obj.playlistmedia_set.order_by('position'), many=True).data

    def get_favorites_count(self, obj):
        favorites = obj.favorites.all()[:2]
        count = obj.favorites.count()
        if count == 0:
            return ""
        elif count <= 2:
            return ', '.join(user.username for user in favorites)
        else:
            usernames = ', '.join(user.username for user in favorites)
            return f"{usernames} and {count - 2} others"

    def get_media_count(self, obj):
        return obj.playlistmedia_set.count()


class PlaylistMediaSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlaylistMedia
        fields = ('id', 'playlist', 'media', 'position')
        depth = 1