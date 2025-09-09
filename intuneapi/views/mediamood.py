from rest_framework.viewsets import ViewSet
from rest_framework.response import Response
from rest_framework import serializers, status
from intuneapi.models import MediaMood, Media, Mood

class MediaMoodView(ViewSet):
  def list(self, request):
      mediamoods = MediaMood.objects.all()
      serializer = MediaMoodSerializer(mediamoods, many=True)
      return Response(serializer.data)

  def create(self, request):
      media = Media.objects.get(pk=request.data["media_id"])
      mood = Mood.objects.get(pk=request.data["mood_id"])
      mediamood = MediaMood.objects.get_or_create(
          media=media,
          mood=mood
      )
      serializer = MediaMoodSerializer(mediamood)
      return Response(serializer.data, status=status.HTTP_201_CREATED)

  def destroy(self,request,pk):
      try:
          mediamood = MediaMood.objects.get(pk=pk)
          mediamood.delete()
          return Response(None, status=status.HTTP_204_NO_CONTENT)
      except MediaMood.DoesNotExist:
          return Response({'error': 'MediaMood not found'}, status=status.HTTP_404_NOT_FOUND)

class MediaMoodSerializer(serializers.ModelSerializer):
    class Meta:
        model = MediaMood
        fields = ('id', 'media', 'mood')
        depth = 1