from django.shortcuts import render, redirect
from django.http import JsonResponse, HttpResponseRedirect
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.response import Response
import os
from django.contrib.auth.models import User

from base.serializers import UserSerializer, UserSerializerWithToken

from base.models import UserProfile


# JWT serialization
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.views import TokenObtainPairView

# password hasher
from django.contrib.auth.hashers import make_password

# Error handling
from rest_framework import status

# for sending mails and generate token
from django.urls import reverse
from django.core.mail import EmailMessage
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.views import View
from django.utils.encoding import force_bytes, DjangoUnicodeDecodeError
from django.utils.encoding import force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from django.contrib.sites.shortcuts import get_current_site
from .utils import token_generator

class MyTokenObtainPairSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        try:
            data = super().validate(attrs)
            serializer = UserSerializerWithToken(self.user).data
            for k, v in serializer.items():
                data[k] = v
            return data
        except:
            data = {'message': 'Login ou mot de passe érroné'}
            return data

class MyTokenObtainPairView(TokenObtainPairView):
    serializer_class = MyTokenObtainPairSerializer


# ------------Users-------------
@api_view(['POST', 'GET'])
def registerUser(request):
    data = request.data

    try:

        user = User.objects.create(
            first_name=data['name'],
            username=data['username'],
            email=data['email'],
            password= make_password(data['password']),
            is_active = False
        )

        userProfile = UserProfile.objects.create(user=user)

        serializer = UserSerializerWithToken(user, many=False)

        # getting the domain we are on
        domain = get_current_site(request).domain
        # encode uid
        uidb64 = urlsafe_base64_encode(force_bytes(user.pk))
        # token
        token = token_generator.make_token(user)
        # relative url to verification
        link = reverse("email-verify", kwargs={'uidb64':uidb64, 'token': token})
        # activate url
        activate_url = 'http://'+domain+link
        # body
        body_email = "Bonjour, "+user.first_name +' Veuillez vérifier votre email \n'+activate_url

        mailToSend = EmailMessage(
            'Activation Email',
            body_email,
            'mhirimohamed002@gmail.com',
            [user.email],
        )
        mailToSend.send(fail_silently=False)

        return Response(serializer.data)
    except Exception as e:
        message = {'detail': 'Utilisateur avec cet email existe deja'}
        return Response(message, status = status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
def resetPassword(request):
    data = request.data

    try:
        try:
            user = User.objects.get(email=data['email'])

            # getting the domain we are on
            domain = get_current_site(request).domain
            # encode uid
            uidb64 = urlsafe_base64_encode(force_bytes(user.pk))
            # token
            token = token_generator.make_token(user)
            # relative url to verification
            link = reverse("email-reset-password", kwargs={'uidb64':uidb64, 'token': token})
            # activate url
            activate_url = 'http://'+domain+link
            # body
            body_email = "Bonjour, "+user.first_name +' Cliquer sur ce lien pour modifier votre mot de passe \n'+activate_url

            mailToSend = EmailMessage(
                'Activation Email',
                body_email,
                'mhirimohamed002@gmail.com',
                [user.email],
            )
            mailToSend.send(fail_silently=False)

            return Response('Veuillez consulter votre email pour modifier votre mot de passe')
        except Exception as e:
            return Response("Aucun compte n'est creer avec ce email")
    except Exception as e:
        message = {'error': 'Quelque chose ne marche pas veuillez reesayer plus tard ou nous envoyez un email'}
        return Response(message, status = status.HTTP_400_BAD_REQUEST)


class RedirectResetPassword(View):
    def get(self, request, uidb64, token):
        try:
            id= force_str(urlsafe_base64_decode(uidb64))
            user = User.objects.get(pk=id)

            if not token_generator.check_token(user, token):
                message = "Votre temp de changer le mot de passe est dépassé veuillez renvoyez votre email"
                return message

            url = "http://127.0.0.1:3000/reset-password-page/" + id
            return HttpResponseRedirect(url)
        except Exception as ex:
            pass


class VerifyEmail(View):
    def get(self, request, uidb64, token):
        try:
            id= force_str(urlsafe_base64_decode(uidb64))
            user = User.objects.get(pk=id)

            if not token_generator.check_token(user, token):
                return HttpResponseRedirect("http://127.0.0.1:3000/alreadyverified")

            if user.is_active:
                return HttpResponseRedirect("http://127.0.0.1:3000/emailverified")

            user.is_active = True
            user.save()
            return HttpResponseRedirect("http://127.0.0.1:3000/emailverified")
        except Exception as ex:
            pass



@api_view(['POST'])
def resetPasswordUser(request):
    data = request.data
    print(data)
    user = User.objects.get(pk=data['id'])
    user.password = make_password(data['password'])
    user.save()

    return Response("Mot de passe modifier avec succèes vous pouvez vous connecter")

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def getUserProfile(request):
    user = request.user
    serializer = UserSerializer(user, many=False)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def getUserById(request, pk):

    user = User.objects.get(pk=pk)
    serializer = UserSerializer(user, many=False)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated,IsAdminUser])
def getUsers(request):
    users = User.objects.all().order_by('-id')
    serializer = UserSerializer(users, many=True)
    return Response(serializer.data)


@api_view(['PUT'])
@permission_classes([IsAuthenticated, IsAdminUser])
def updateUserProfileById(request, pk):

    user = User.objects.get(pk=pk)

    data = request.data

    user.first_name = data['name']
    user.username = data['email']
    user.email = data['email']
    user.is_staff = data['isAdmin']
    user.is_superuser = data['isAdmin']

    user.save()

    userPorfile = UserProfile.objects.get(user=user)

    userPorfile.address = data['address']
    userPorfile.city = data['city']
    userPorfile.postalCode = data['postalCode']
    userPorfile.country = data['country']
    userPorfile.phone = data['phone']


    if data['avatar'] != '':
        userPorfile.avatar = request.FILES.get('avatar')
    

    userPorfile.save()
    serializer = UserSerializerWithToken(user, many=False)

    return Response(serializer.data)

@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def updateUserProfile(request):
    user = request.user

    data = request.data

    user.first_name = data['name']
    user.username = data['email']
    user.email = data['email']

    user.save()

    userPorfile = UserProfile.objects.get(user=user)

    userPorfile.address = data['address']
    userPorfile.city = data['city']
    userPorfile.postalCode = data['postalCode']
    userPorfile.country = data['country']
    userPorfile.phone = data['phone']


    if request.FILES.get('avatar'):
        os.remove(userPorfile.avatar.path)
        userPorfile.avatar = request.FILES.get('avatar')

    userPorfile.save()
    serializer = UserSerializerWithToken(user, many=False)
    return Response(serializer.data)

@api_view(['DELETE'])
@permission_classes([IsAdminUser])
def deleteUserById(request, pk):
    user = User.objects.get(pk=pk)
    user.delete()
    return Response('User Supprimé')


@api_view(['POST'])
def contactMessage(request):
    data = request.data
    message= data['message']
    subject = data['subject']
    name = data['name']
    email = data['email']

    body = name + "\n \n" + message

    mailToSend = EmailMessage(
            subject,
            body,
            email,
            ["mhirimohamed002@gmail.com"],
        )
    mailToSend.send(fail_silently=False)
    return Response('Message Envoyé avec succèes')
