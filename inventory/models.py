from django.db import models
from django.contrib.auth.models import User

class Item(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=200, verbose_name='商品名')
    quantity = models.IntegerField(default=0, verbose_name='在庫数')
    price = models.IntegerField(default=0, verbose_name='単価')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
