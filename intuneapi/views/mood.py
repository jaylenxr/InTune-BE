from rest_framework.viewsets import ViewSet
from rest_framework.response import Response
from rest_framework import serializers, status
from rest_framework.decorators import action
from intuneapi.models import Mood, Media

class MoodView(ViewSet):
    def retrieve(self,request, pk):
        mood = Mood.objects.get(pk=pk)
        serializer = MoodSerializer(mood)
        return Response(serializer.data)

    def list(self, request):
        moods = Mood.objects.all()
        serializer = MoodSerializer(moods, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def media(self, request, pk=None):
        """Get all media items for a specific mood"""
        from intuneapi.views.media import MediaSerializer
        try:
            mood = Mood.objects.get(pk=pk)
        except Mood.DoesNotExist:
            return Response({'error': 'Mood not found'}, status=status.HTTP_404_NOT_FOUND)

        media_items = Media.objects.filter(mediamood__mood=mood)
        serializer = MediaSerializer(media_items, many=True)
        return Response(serializer.data)

class MoodSerializer(serializers.ModelSerializer):
    class Meta:
        model = Mood
        fields = ('id', 'name')
        depth = 1