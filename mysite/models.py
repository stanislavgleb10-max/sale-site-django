from django.db import models
from django.contrib.auth.hashers import make_password # для того что би наш пароль біл вбезапасности ну типо его ми херширували


class User(models.Model): #models.Model  описует какойто предмет типо какой цвет какой он вигляд цена 
    name = models.CharField(max_length = 15)
    surname = models.CharField(max_length = 15) #CharField єто текстовое поле для символов, тексти и так далее
    email = models.EmailField(unique=True)  #unique=True  нельзя два раза заоегестрирівать себя на одной почте
    password = models.CharField(max_length=64)

    def set_password(self, raw_password):
        self.password = make_password(raw_password)
        self.save

    def __str__(self):
        return f"{self.name} {self.surname}"

class Brend(models.Model):
    brend = models.CharField(max_length = 15)
    price = models.IntegerField()# IntegerField тоже текствое поле для целих чисел

class Category(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name

class Product(models.Model):
    user= models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="products"
    )
    category = models.ForeignKey(
        Category, 
        on_delete=models.SET_NULL,
        null=True,
        related_name="products"

    )
    title = models.CharField(max_length=64)
    description = models.TextField()
    price = models.DecimalField(max_digits=15, decimal_places=2)
    image = models.ImageField(upload_to="products/", null=True, blank=True)
    created_at = models.DateTimeField(null = True, auto_now_add=True)

    def __str__(self):
        return self.title
    
class Comment(models.Model):
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="comments"
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
    )
    text = models.TextField()
    created_at = models.DateTimeField(null=True, auto_now_add=True)
    def __str__(self):
        return self.text[:30]
    

    