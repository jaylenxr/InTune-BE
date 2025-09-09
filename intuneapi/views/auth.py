from rest_framework.decorators import api_view
from rest_framework.response import Response
from intuneapi.models import User


@api_view(['POST'])
def check_user(request):

    uid = request.data['uid']

    user = User.objects.filter(uid=uid).first()

    if user is not None:
        data = {
            'id': user.id,
            'uid': user.uid,
            'username': user.username,
            'first_name': user.first_name,
            'last_name': user.last_name
        }
        return Response(data)
    else:
        # Bad login details were provided. So we can't log the user in.
        data = {'valid': False}
        return Response(data)


@api_view(['POST'])
def register_user(request):
    '''Handles the creation of a new user for authentication

    Method arguments:
      request -- The full HTTP request object
    '''

    user = User.objects.create(
        uid=request.data['uid'],
        username=request.data['username'],
        first_name=request.data['first_name'],
        last_name=request.data['last_name']
    )

    # Return the user info to the client
    data = {
        'id': user.id,
        'uid': user.uid,
        'username': user.username,
        'first_name': user.first_name,
        'last_name': user.last_name
    }
    return Response(data)