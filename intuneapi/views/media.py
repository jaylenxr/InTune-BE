from django.http import HttpResponseServerError
from rest_framework.viewsets import ViewSet
from rest_framework.response import Response
from rest_framework import serializers, status
from rest_framework.decorators import action
from intuneapi.models import Media, MediaType, MediaMood, Mood, User


class MediaView(ViewSet):
    def retrieve(self, request, pk):
        try:
            media= Media.objects.get(pk=pk)
            serializer = MediaSerializer(media)
            return Response(serializer.data)
        except Media.DoesNotExist:
            return Response({'error': 'Media not found'}, status=status.HTTP_404_NOT_FOUND)

    def list(self, request):
        media = Media.objects.all()

        type_id = request.query_params.get('typeId', None)
        mood_id = request.query_params.get('moodId', None)

        if type_id:
            media = media.filter(type_id=type_id)
        if mood_id:
            media = media.filter(mediamood__mood_id=mood_id)

        serializer = MediaSerializer(media, many=True)
        return Response(serializer.data)


    def create(self, request):

        mediatype = MediaType.objects.get(pk=request.data["type"])
        user = User.objects.get(pk=request.data["user_id"])
        media= Media.objects.create(
            user=user,
            title=request.data["title"],
            type=mediatype,
            creator=request.data["creator"],
            description=request.data["description"],
            link_url=request.data["link_url"],
            thumbnail_url=request.data["thumbnail_url"],
            source=request.data["source"],
        )
        if "moods" in request.data:
            for mood_id in request.data["moods"]:
                mood = Mood.objects.get(pk=mood_id)
                MediaMood.objects.get_or_create(media=media, mood=mood)
            """this allows our many to many to be put into action... when we create a media, we can assign more than one mood to it. by iterating thru the list of moods, this creates the link via the MediaMood join table"""

        serializer = MediaSerializer(media)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def update(self, request, pk):
        media= Media.objects.get(pk=pk)

        media.title = request.data["title"]
        media.creator = request.data["creator"]
        media.description = request.data["description"]
        media.link_url = request.data["link_url"]
        media.thumbnail_url = request.data["thumbnail_url"]
        media.source = request.data["source"]

        if "type" in request.data:
            media.type = MediaType.objects.get(pk=request.data["type"])
        media.save()

        if "moods" in request.data:
            MediaMood.objects.filter(media=media).delete()
            for mood_id in request.data["moods"]:
                mood = Mood.objects.get(pk=mood_id)
                MediaMood.objects.get_or_create(media=media, mood=mood)
            """this gives us this ability to update moods on a media... it removes existing moods & adds newly selected moods upon update (this our many to many)"""

        return Response(None, status=status.HTTP_204_NO_CONTENT)

    def destroy(self, request, pk):
        try:
            media = Media.objects.get(pk=pk)
            media.delete()
            return Response(None, status=status.HTTP_204_NO_CONTENT)
        except Media.DoesNotExist:
            return Response({'error': 'Media not found'}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=True, methods=['get'])
    def moods(self, request, pk=None):
        from intuneapi.views.mood import MoodSerializer
        try:
            media = Media.objects.get(pk=pk)
        except Media.DoesNotExist:
            return Response({'error': 'Media not found'}, status=status.HTTP_404_NOT_FOUND)

        moods = Mood.objects.filter(mediamood__media=media)
        """by using the join MediaMood jointable, we are able to get all moods linked to a specific media"""

        serializer = MoodSerializer(moods, many=True)
        return Response(serializer.data)

class MediaSerializer(serializers.ModelSerializer):
    moods = serializers.SerializerMethodField()
    media_type = serializers.CharField(source='type.name', read_only=True)

    class Meta:
        model = Media
        fields = ('id', 'user_id', 'title', 'creator', 'type', 'description', 'link_url', 'thumbnail_url', 'source', 'created_at', 'media_type', 'moods')
        depth = 1

    def get_moods(self, obj):
        from intuneapi.views.mood import MoodSerializer
        moods = Mood.objects.filter(mediamood__media=obj)
        return MoodSerializer(moods, many=True).data