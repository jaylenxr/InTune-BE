from rest_framework.viewsets import ViewSet
from rest_framework.response import Response
from rest_framework import serializers, status
from intuneapi.models import MediaType, Media

class MediaTypeView(ViewSet):
    def retrieve(self, request, pk):
        mediatype = MediaType.objects.get(pk=pk)
        serializer = MediaTypeSerializer(mediatype)
        return Response(serializer.data)

    def list(self, request):
        mediatypes = MediaType.objects.all()
        serializer = MediaTypeSerializer(mediatypes, many=True)
        return Response(serializer.data)

class MediaTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = MediaType
        fields = ('id', 'name')
