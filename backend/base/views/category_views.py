from django.shortcuts import render

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.response import Response

from django.contrib.auth.models import User
from base.models import Category
from base.serializers import CategorySerializer
import os

# Error handling
from rest_framework import status


# -----------Category-------------
@api_view(['POST'])
@permission_classes([IsAuthenticated, IsAdminUser])
def createCategory(request):
    data = request.data
   
    try:
        category = Category.objects.create(
            name=data['name'],
            image=request.FILES.get('image'), 
        )
       
        serializer = CategorySerializer(category, many=False)
        return Response(serializer.data)
    except:
        message = {'detail': 'category existe deja'}
        return Response(message, status = status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
def getCategories(request):
    categories = Category.objects.all().order_by('-id')
    serialiser = CategorySerializer(categories, many=True)
    
    return Response(serialiser.data)

@api_view(['GET'])
def getCategoryById(request, pk):
   
    category = Category.objects.get(id=pk)
    
    serialiser = CategorySerializer(category, many=False)
    
    return Response(serialiser.data)


@api_view(['DELETE'])
@permission_classes([IsAdminUser])
def deleteCategoryById(request, pk):
    print(pk)
    category = Category.objects.get(id=pk)
    os.remove(category.image.path)
    category.delete()
    
    return Response("category deleted")

@api_view(['PUT'])
@permission_classes([IsAdminUser])
def updateCategoryById(request, pk):
    data = request.data
   
    category = Category.objects.get(id=pk)
    
    category.name = data['name']
    if request.FILES.get('image'):
        os.remove(category.image.path)
        category.image = request.FILES.get('image')
        
    category.save()
    serializer = CategorySerializer(category, many=False)
    
    return Response(serializer.data)




