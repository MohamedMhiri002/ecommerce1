from django.shortcuts import render

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.response import Response

from django.contrib.auth.models import User
from base.models import Review, UserProfile, Product

from base.serializers import ProductSerializer, ReviewSerializer, CategorySerializer 
from django.db.models import Avg
# Error handling
from rest_framework import status
from django.utils import timezone

# -----------Category-------------
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def addReview(request):
    data = request.data
    product = Product.objects.get(_id=data.get('product_id'))
    user = request.user
    try:
        review = Review.objects.create(
            name=data['name'],
            product=product,
            user=user,
            comment=data.get('comment'),
            rating=data.get('rating'),
            createdAt=timezone.now() 
        )
        product.numReviews += 1
        
        average_rating = Review.objects.filter(product=product).aggregate(Avg('rating'))['rating__avg']
        product.rating = average_rating
        product.save()
        serializer = ReviewSerializer(review, many=False)
        return Response(serializer.data)
    except:
        message = {'detail': 'review error view'}
        return Response(message, status = status.HTTP_400_BAD_REQUEST)
    
    
@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def deleteReviewById(request, pk):
    review = Review.objects.get(_id=pk)
    product = Product.objects.get(_id= review.product._id)
    review.delete()
    
    product.numReviews -= 1
    average_rating = Review.objects.filter(product=product).aggregate(Avg('rating'))['rating__avg']
    product.rating = average_rating
    product.save()
    
    return Response("review deleted")    


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def getReviewsByProduct(request, pk):
    print("inside")
    product = Product.objects.get(_id=pk)
    reviews = Review.objects.filter(product=product)
    print(reviews)
    serializer = ReviewSerializer(reviews, many=True)
    return Response(serializer.data)
    
