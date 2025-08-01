from django.shortcuts import render

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.response import Response

from base.models import Brand
from base.serializers import BrandSerializer
import os

# Error handling
from rest_framework import status


# -----------Category-------------
@api_view(['POST'])
@permission_classes([IsAuthenticated, IsAdminUser])
def createBrand(request):
    data = request.data
    try:
        brand = Brand.objects.create(
            name=data['name'],
            image=request.FILES.get('image'), 
        )
       
        serializer = BrandSerializer(brand, many=False)
        return Response(serializer.data)
    except:
        message = {'detail': 'category existe deja'}
        return Response(message, status = status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
def getBrands(request):
    brands = Brand.objects.all().order_by('-id')
    serialiser = BrandSerializer(brands, many=True)
    
    return Response(serialiser.data)

@api_view(['GET'])
def getBrandById(request, pk):
   
    brand = Brand.objects.get(id=pk)
    
    serialiser = BrandSerializer(brand, many=False)
    
    return Response(serialiser.data)


@api_view(['DELETE'])
@permission_classes([IsAdminUser])
def deleteBrandById(request, pk):
    print(pk)
    brand = Brand.objects.get(id=pk)
    os.remove(brand.image.path)
    brand.delete()
    
    return Response("category deleted")

@api_view(['PUT'])
@permission_classes([IsAdminUser])
def updateBrandById(request, pk):
    data = request.data
   
    brand = Brand.objects.get(id=pk)
    
    brand.name = data['name']
    if request.FILES.get('image'):
        os.remove(brand.image.path)
        brand.image = request.FILES.get('image')
        
    brand.save()
    serializer = BrandSerializer(brand, many=False)
    
    return Response(serializer.data)




