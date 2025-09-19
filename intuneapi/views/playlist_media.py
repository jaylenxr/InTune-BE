from rest_framework.viewsets import ViewSet
from rest_framework.response import Response
from rest_framework import serializers, status
from intuneapi.models import PlaylistMedia, Playlist, Media

class PlaylistMediaView(ViewSet):
    def list(self, request):
        playlist_media = PlaylistMedia.objects.all()

        playlist_id = request.query_params.get('playlist_id', None)
        if playlist_id:
            playlist_media = playlist_media.filter(playlist_id=playlist_id)

        serializer = PlaylistMediaSerializer(playlist_media, many=True)
        return Response(serializer.data)

    def create(self, request):
        playlist = Playlist.objects.get(pk=request.data["playlist_id"])
        media = Media.objects.get(pk=request.data["media_id"])

        """this gets the next posotion w/in playlist"""
        last_position = PlaylistMedia.objects.filter(playlist=playlist).count()
        position = request.data.get('position', last_position)

        playlist_media = PlaylistMedia.objects.create(
            playlist=playlist,
            media=media,
            position=position
        )
        serializer = PlaylistMediaSerializer(playlist_media)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def update(self, request, pk):

        """reorder media inside a playlist (update position)"""

        playlist_media = PlaylistMedia.objects.get(pk=pk)
        playlist_media.position = request.data.get("position", playlist_media.position)
        playlist_media.save()
        serializer = PlaylistMediaSerializer(playlist_media)
        return Response(serializer.data)

    def destroy(self, request, pk):
        playlist_media = PlaylistMedia.objects.get(pk=pk)
        playlist_media.delete()
        return Response(None, status=status.HTTP_204_NO_CONTENT)

class PlaylistMediaSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlaylistMedia
        fields = ('id', 'playlist', 'media', 'position')
        depth = 1
