from django.shortcuts import render, redirect
from django.http import HttpResponse
from .models import User, Product, Brend, Comment, Category
from django.contrib.auth.hashers import check_password, make_password

def userAc(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect("/signIn/")
    user = User.objects.get(id=user_id)
    products = user.products.all()
    return render(request, "userAc.html", {
        "user": user,
        "products": products
    })

def index(request):
    search = request.GET.get("search")
    if search:
        products = Product.objects.filter(title__icontains=search)
    else:
        products = Product.objects.all().order_by("-id")
    return render(request, "index.html", {"products": products, "query": search})
    

def addUser(request):
    user1 = User.objects.create(name="Mike", surname="Tomson")
    return HttpResponse(f"добавлен юзер: {user1.id}")

def addBrend(request):
    brend1 = Brend.objects.create(brend="Nike", price="250")
    return HttpResponse(f"добавлен бренд: {brend1.id}")

def signUp(request):
    if request.method == "POST":
        name = request.POST.get("name")
        surname = request.POST.get("surname")
        email = request.POST.get("email")
        password = request.POST.get("password")
        repeatpassword = request.POST.get("repeatpassword")
        if password != repeatpassword:
            return HttpResponse("[ ! ]Error")
        if User.objects.filter(email=email).exists():
            return HttpResponse("this email is busy")
        user = User(name=name, surname=surname, email=email, password=make_password(password))
        user.save()
        return HttpResponse("You have registered!")
    return render(request, "signUp.html")

def signIn(request):
    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return HttpResponse("Not found account")
        if not check_password(password, user.password):
            return HttpResponse("Wrong password")

        request.session["user_id"] = user.id
        return redirect("/userAc/")
    return render(request, "signIn.html")

def editProfile(request):
    user_id = request.session.get("user_id") # session.get когда ми зашли нам даеться ключ с которим я могу пользуваться определеним персаналом
    if not user_id:
        return redirect("/signIn/")
    user = User.objects.get(id=request.session["user_id"])

    if request.method == "POST":
        user.name = request.POST.get("name")
        user.surname = request.POST.get("surname")
        user.save()
        return redirect("/userAc/")
    
    return render(request, "editProfile.html", {"user" : user})

def changePassword(request):
    user = User.objects.get(id=request.session["user.id"])

    if request.method == "POST":
        old = request.POST.get("old")
        new = request.POST.get("new")

        if not check_password(old, user.password):
            return HttpResponse("Старый пароль неверный")
        
        user.password = make_password(new)
        user.save()
        return redirect("/userAc/")
    
    return render(request, "changePassword.html")

def productAdd(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect("/signIn/")
    categories = Category.objects.all()
    if request.method == "POST":
        Product.objects.create(
            user_id=user_id,
            category_id=request.POST["category"],
            title=request.POST["title"],
            description=request.POST["description"],
            price=request.POST["price"],
            image=request.FILES["image"]
        )
        return redirect("/userAc/")
    
    return render(request, "productAdd.html", {"categories": categories})

def productEdit(request, id):
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect("/signIn/")
    try:
        product = Product.objects.get(id=id, user_id=user_id)
    except Product.DoesNotExist:
        return HttpResponse("Товар не найден!")
    
    if request.method == "POST":
        product.title = request.POST["title"]
        product.description = request.POST["description"]
        product.price = request.POST["price"]
        if request.FILES["image"]:
            product.image = request.FILES["image"]
        product.save()
        return redirect("/userAc/")
    return render(request, "productEdit.html", {"product": product})

def product(request, id):
    try:
        product = Product.objects.get(id=id)
    except Product.DoesNotExist:
        return HttpResponse("Товар не найден!")
    
    return render(request, "product.html", {"product": product})

def productDelete(request, id):
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect("/signIn/")
    try:
        product = Product.objects.get(id=id, user_id=user_id)
    except Product.DoesNotExist:
        return HttpResponse("Товар не найден!")
    product.delete()
    return redirect("/userAc/")

def deleteProfile(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect("/signIn/")
    if Product.objects.filter(user_id=user_id).exists():
        return redirect("/editProfile/")
    user = User.objects.get(id=user_id)
    user.delete()

    return redirect("/index/")

def accountDelete(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect('/signIn/')
    if request.method=="POST":
        user = User.objects.get(id=user_id)
        user.delete()
        request.session.flush()
        return redirect("/")


def commentAdd(request, product_id):
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect("/signIn/")
    if request.method == "POST":
        Comment.objects.create(
            product_id=product_id,
            user_id=user_id,
            text=request.POST["text"],
        )
    return redirect(f"/product/{product_id}/")

# Должен я єто знать на все 100%
def productBuy(request, id):
    try:
        product = Product.objects.get(id=id)
    except Product.DoesNotExist:
        return HttpResponse("Товар не найден!")    

    return render(request, "productBuy.html", {"product":product})

#######################################----CART----#####################################

def addToCart(request, id):
    cart = request.session.get("cart", [])
    if id not in cart:
        cart.append(id)
    request.session["cart"] = cart
    return redirect("/")

def cart(request):
    cart = request.session.get("cart", [])  # загружаем карти 
    products = Product.objects.filter(id__in=cart)
    total = sum(p.price for p in products)
    return render(request, "cart.html", {"products": products, "total": total})