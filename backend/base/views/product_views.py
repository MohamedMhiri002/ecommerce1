from django.shortcuts import render
import json
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.response import Response
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger

from django.contrib.auth.models import User
from base.models import Product, Category, Images, Properties, Brand, SizeQtyPrice
from base.serializers import ProductSerializer, ImagesSerializer, CategorySerializer 
import os
# Error handling
from rest_framework import status
from itertools import combinations


# ---------------Products--------------
@api_view(['GET'])
def getProducts(request):
    products = Product.objects.all().order_by('-_id')
    serializer = ProductSerializer(products, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def getProduct(request, pk):
    product = Product.objects.get(_id=pk)
    serialiser = ProductSerializer(product, many=False)
    
    return Response(serialiser.data)

@api_view(['GET'])
def getBestSellerProducts(request):
    product = Product.objects.all()
    serialiser = ProductSerializer(product, many=True)
    return Response(serialiser.data)

# @api_view(['GET'])
# def getBestSellerBrands(request):
#     products = Product.objects.filter().order_by('quantitySelled')
    
#     brand_quantities = {}

# # Loop through each product
#     for product in products:
#         brand = product.brand
#         quantity = product.quantitySelled
        
#         # Add quantity to the total for the corresponding brand
#         if brand in brand_quantities:
#             brand_quantities[brand] += quantity
#         else:
#             brand_quantities[brand] = quantity         
#     #transform a dictionary into a tupple and sort it by the value x[1] ind decendding order -x[1] and return a new list of tupples 
#     newListOfDict = sorted(brand_quantities.items(), key=lambda x: (-x[1], x[0]) )

#     # Get the first elements in a list of tupples and get only the first 5 elementss
#     listOfBrand = list(zip(*newListOfDict))[0][:5]
    
#     # cleanedList = [x for x in listDuplicatedValueRemoved[:5] if x != ' ']

    
#     # for item in cleanedList
#     #     finalList.append(item)
    
#     return Response(listOfBrand)

@api_view(['GET'])
def getMostRecentProducts(request):
    product = Product.objects.all().order_by('-createdAt')[:3]
    serialiser = ProductSerializer(product, many=True)
    return Response(serialiser.data)

@api_view(['GET'])
def getMostPopularProducts(request):
    product = Product.objects.all().order_by('-rating')[:10]
    serialiser = ProductSerializer(product, many=True)
    return Response(serialiser.data)

@api_view(['GET'])
def getProductByCategoryId(request, pk):
    category = Category.objects.get(pk=pk)
    products = Product.objects.filter(category=category)
    serialiser = ProductSerializer(products, many=True)
    return Response(serialiser.data)

@api_view(['GET'])
def getProductsByBrand(request, pk):
    products = Product.objects.filter(brand=pk)
    serialiser = ProductSerializer(products, many=True)
    return Response(serialiser.data)


@api_view(['POST'])
@permission_classes([IsAuthenticated, IsAdminUser])
def addProduct(request):
    user = request.user
    data = request.data
    
    images = request.FILES.getlist('images[]')
        
    category = Category.objects.get(name=data['category'])
    brand = Brand.objects.get(name=data['brand'])
   
    try: 
        product = Product.objects.create(
            user = user,
            category = category,
            name = data['name'],
            brand = brand,
            badge = data['badge'],
            description = data['description'],
        )
        
        details = data['details']
        list = json.loads(details)
        for d in list:
            detail = Properties.objects.create(
                product = product,
                name = d["nameDetail"],
                value = d["valueDetail"],
            )
       
        for i in images:
            item = Images.objects.create(
                product = product,
                image = i
            )
        
        sizesAndPrices = json.loads(data["sizesAndPrices"])
        
        for s in sizesAndPrices:
            size = SizeQtyPrice.objects.create(
                product=product,
                size=s["size"],
                price=s["price"],
                discount=s["discount"],
                countInStock=s["countInStock"]
            )
        
        
        serializer = ProductSerializer(product, many=False)
        return Response(serializer.data)
        
    except:
        message = {'detail': 'Ajouter produit view erreur'}
        return Response(message, status = status.HTTP_400_BAD_REQUEST)
 


@api_view(['PUT'])
@permission_classes([IsAuthenticated, IsAdminUser])
def updateProductById(request, pk):
    data = request.data
    
    product = Product.objects.get(_id=pk)
    category = Category.objects.get(name=data['category'])
    brand = Brand.objects.get(name=data['brand'])
    
    product.name = data['name']
    product.user = request.user
    product.category = category
    product.brand = brand
    product.description =data['description']
    product.badge =data['badge']
    product.save()
    
    previousImgs = data['previousImages']
    listPreviousImages = json.loads(previousImgs)
    
    listIdsPreviousImages= [dictionary["id"] for dictionary in listPreviousImages]
    
    imagesProductTodelete = Images.objects.filter(product=product).exclude(id__in=listIdsPreviousImages)

    for i in imagesProductTodelete:
        os.remove(i.image.path)
        i.delete() 
    
    images = request.FILES.getlist('images[]')
    if images != '': 
        for i in images:
                item = Images.objects.create(
                    product = product,
                    image = i
                )           
                
    details = data['details']
    listDetails = json.loads(details)
    
    listIdsPreviousDetails= [dictionary["id"] for dictionary in listDetails]
    
    detailsProductToDelete = Properties.objects.filter(product = product).exclude(id__in=listIdsPreviousDetails)
    
    for j in detailsProductToDelete:
        j.delete()
    
    detailsToEdit = Properties.objects.filter(product=product)
    
    idsOfProductsFetched = []
    for k in detailsToEdit:
        idsOfProductsFetched.append(k.id)
        
    for d in listDetails:
        if d["id"] not in idsOfProductsFetched:
            detail = Properties.objects.create(
                product = product,
                name = d["nameDetail"],
                value = d["valueDetail"],
            ) 
        else:
            detailsToEdit = Properties.objects.get(id=d["id"])
            
            detailsToEdit.name = d["nameDetail"]
            detailsToEdit.value = d["valueDetail"]
            detailsToEdit.save()
     
            
    listSizesAndPrices = json.loads(data['sizesAndPrices'])
    
    listIdsSizesAndPrices= [dictionary["id"] for dictionary in listSizesAndPrices]
    
    sizesAndPricesToDelete = SizeQtyPrice.objects.filter(product = product).exclude(id__in=listIdsSizesAndPrices)
    
    for s in sizesAndPricesToDelete:
        s.delete()
    
    sizessToEdit = SizeQtyPrice.objects.filter(product=product)
    
    idsOfSizesFetched = []
    for si in sizessToEdit:
        idsOfSizesFetched.append(si.id)
        
    for d in listSizesAndPrices:
        if d["id"] not in idsOfSizesFetched:
            
            size = SizeQtyPrice.objects.create(
                product = product,
                size = d['size'],
                price = d['price'],
                countInStock = d['countInStock'],
                discount = d['discount'],
            ) 
        else:
            sizesToEdit = SizeQtyPrice.objects.get(id=d["id"])
            sizesToEdit.size = d["size"]
            sizesToEdit.price = d["price"]
            sizesToEdit.countInStock = d["countInStock"]
            sizesToEdit.discount = d["discount"]
            sizesToEdit.save()
     
    
    serializer = ProductSerializer(product, many=False)
    return Response(serializer.data)
    
@api_view(['DELETE'])
@permission_classes([IsAuthenticated, IsAdminUser])   
def deleteProductById(request, pk):
    product = Product.objects.get(_id=pk)
    images = Images.objects.filter(product=product)
    for i in images:
        os.remove(i.image.path)
    product.delete()
    return Response('Produit supprimé avec succées')