from rest_framework.viewsets import ViewSet
from rest_framework.response import Response
from rest_framework import serializers, status
from rest_framework.decorators import action
from intuneapi.models import User

class UserView(ViewSet):
    def username_availability(self, username, exclude_pk=None):
        queryset = User.objects.filter(username__iexact=username)
        if exclude_pk:
            queryset = queryset.exclude(pk=exclude_pk)
        return not queryset.exists()

    def retrieve (self, request, pk):
        try:
            user = User.objects.get(uid=pk)
            serializer = UserSerializer(user)
            return Response(serializer.data)
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)

    def list (self, request):
        users = User.objects.all()
        serializer = UserSerializer(users, many=True)
        return Response(serializer.data)

    def create(self, request):
        # checks if username already exists
        if User.objects.filter(username__iexact=request.data["username"]).exists():
            return Response(
                {"error": "Username already taken"},
                status=status.HTTP_400_BAD_REQUEST
            )

        user = User.objects.create(
            uid=request.data["uid"],
            username=request.data["username"],
            first_name=request.data.get("first_name", ""),
            last_name=request.data.get("last_name", ""),
        )
        serializer = UserSerializer(user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def update(self, request, pk):
        user = User.objects.get(pk=pk)
         #checks if updated username is already taken by another user
        if User.objects.filter(username__iexact=request.data["username"]).exclude(pk=pk).exists():
            return Response(
                {"error": "Username already taken"},
                status=status.HTTP_400_BAD_REQUEST
            )
        user.uid=request.data["uid"]
        user.username = request.data["username"]
        user.first_name = request.data.get["first_name"]
        user.last_name = request.data.get["last_name"]
        user.save()
        return Response(None, status=status.HTTP_204_NO_CONTENT)

    def destroy(self, request, pk):
        user = User.objects.get(pk=pk)
        user.delete()
        return Response(None, status=status.HTTP_204_NO_CONTENT)

    @action(detail=False, methods=['get'])
    def availability(self,request):
        """this checks to make sure the username a user is trying to create is not already taken"""
        username = request.GET.get('username','').strip()
        """.strip() removes any leading or trailing whitespace...so if a user tries to use the same username as another user but with added space, the username will still be considered taken."""

        if not username:
            return Response({
                'available':False,
                'message': 'No username provided'
            })

        return Response({'available':self.username_availability(username)})

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username','first_name', 'last_name', 'uid', 'date_joined')
        depth = 1
