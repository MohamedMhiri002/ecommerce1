from django.shortcuts import render
from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.response import Response
import json
from django.contrib.auth.models import User
from base.models import Product, OrderItem, UserProfile,ShippingAddress, Order, Images, SizeQtyPrice
from base.serializers import ProductSerializer, ImagesSerializer, CategorySerializer, UserProfileSerializer, OrderSerializer

from datetime import datetime
from django.utils import timezone
# Error handling
from rest_framework import status

# email
from django.core.mail import EmailMultiAlternatives
from django.conf import settings
from django.template.loader import render_to_string
from django.contrib.sites.shortcuts import get_current_site


@api_view(['POST', 'PUT'])
@permission_classes([IsAuthenticated])
def addOrderItems(request):
    user = request.user
    data = request.data
   
    fetchAllInfoUser = User.objects.get(id=data['userLogin']['id'])
    orderItems = json.loads(data['orderItems'])
    
    if orderItems and len(orderItems) == 0:
        return Response({'detail': 'Pas de produits commandé'}, status = status.HTTP_400_BAD_REQUEST)
    else:
        # 1 create order
        order = Order.objects.create(
            user = user,
            payementMethod = data['payementMethod'],
            taxPrice = data['taxPrice'],
            shippingPrice = data['shippingPrice'],
            totlaPrice = data['totlaPrice'],
        )
        # 2 checkout if the user already had a shipping address 
        
        findUserProfile = UserProfile.objects.get_or_create(user=user)
        
            # 2.1 if yes modified if non added it
       
        findUserProfile[0].address = data['address']
        findUserProfile[0].city = data['city']
        findUserProfile[0].postalCode = data['postalCode']
        findUserProfile[0].country = data['country']
        findUserProfile[0].phone = data['phone']
            
        findUserProfile[0].save()
    
        # 4 create order items and set order to orderItem relationship
            
        for i in orderItems:          
           
            product = Product.objects.get(_id = i['product']['_id'])
            image = Images.objects.filter(product = product)
            
            for s in i['sizeAndQty']:
                price = 0
                sizeQtyPrice = SizeQtyPrice.objects.get(id=s['size']['id'])
                if sizeQtyPrice.discount > 0:
                    price = sizeQtyPrice.price - ((sizeQtyPrice.price * sizeQtyPrice.discount) / 100)
                else:
                    price = sizeQtyPrice.price
                item = OrderItem.objects.create(
                    product = product,
                    order = order,
                    size= sizeQtyPrice,
                    name = product.name,
                    qty= s['qty'],
                    price = price * s['qty'],
                    image = image[0].image
                )
                # 5 update the product stock
                sizeQtyPrice.countInStock -= item.qty
                sizeQtyPrice.quantitySelled += item.qty
                sizeQtyPrice.save()
            
        userProfileForEmail = UserProfile.objects.get(user=user)
        orderItemsForEmail = OrderItem.objects.filter(order=order) 
        domain = get_current_site(request).domain
        activate_url = 'http://'+domain
        template = render_to_string('order_email.html', {'activate_url': activate_url,'order': order, 'orderId': order._id, 'user_name': user.first_name, 'userProfile': userProfileForEmail, 'orderItems': orderItemsForEmail, "orderTotaleBeforeShipping": order.totlaPrice - order.shippingPrice})     
            
        email = EmailMultiAlternatives(
            'Commande Validé',
            template,
            'mhirimohamed002@gmail.com',
            [user.email],
            
        )    
        email.attach_alternative(template, "text/html")
        email.fail_silently = False
        email.send()
        
        serializer = OrderSerializer(order, many=False)        
        return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def getAllOrders(request):
    order = Order.objects.all().order_by('-createdAt')
    serializer = OrderSerializer(order, many=True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def getAllOrdersByUser(request):
    
    order = Order.objects.filter(user=request.user)
   
    serializer = OrderSerializer(order, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def getOrderById(request, pk):
    user = request.user
    try:
        order = Order.objects.get(_id=pk)
        if user.is_staff:
            
            serializer = OrderSerializer(order, many=False)
            return Response(serializer.data)
        else:
            Response({'detail': 'Pas Autorisé de visualiser cette commande'}, status= status.HTTP_400_BAD_REQUEST)
    except:
        return Response({'detail': 'Commande non existante'}, status= status.HTTP_400_BAD_REQUEST)

@api_view(['PUT'])
@permission_classes([IsAuthenticated])   
def updateOrderToPaid(request, pk):
    order = Order.objects.get(_id=pk)
    
    order.isPaid = True
    order.paidAt = timezone.now()
    order.save()
    return Response('commande payé')


@api_view(['DELETE'])
@permission_classes([IsAdminUser])
def deleteOrderById(request, pk):
    order = Order.objects.get(_id=pk)
    order.delete()
    return Response('commande supprimé')


@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def modifyOrderById(request, pk):
    user = request.user
    data = request.data
    
    
    productAndQtys = json.loads(data['productAndQty'])
    
    for prod in productAndQtys:
        orderItem = OrderItem.objects.get(_id = prod['orderItemId'])
        newQty = prod['quantity']
        newPrice = newQty * orderItem.product.price
        orderItem.price = newPrice
        orderItem.qty = newQty
        orderItem.save()
    
    
    order = Order.objects.get(_id=pk)
    
    orderItems = OrderItem.objects.filter(order = order)
    
    newTotale = 0
    for ord in orderItems:
        newTotale += ord.price 
    
    if newTotale > 300:
        order.shippingPrice = 7
        newShippingPrice = 7
    else:
        order.shippingPrice = 0
        newShippingPrice = 0
    
    order.totlaPrice = newTotale + newShippingPrice
    
    order.isDelivered = data['isDelivered']
    if data['isDelivered'] == True and order.deliveredAt == False:
        order.deliveredAt = timezone.now()
    
    order.isPaid = data['isPaid']
    if data['isPaid'] == True and order.paidAt == False:
        order.paidAt = timezone.now()
    
    order.save()
            
    serializer = OrderSerializer(order, many=False)        
    return Response(serializer.data)