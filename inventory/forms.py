from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Item

class SignUpForm(UserCreationForm):
    pass

class ItemForm(forms.ModelForm):
    class Meta:
        model = Item
        fields = ['name', 'quantity', 'price']



class TakeOutForm(forms.Form):
    # 出庫する数量のみを受け付ける
    take_out_quantity = forms.IntegerField(
        label='出庫数量',
        min_value=1, # 最小値は1
        widget=forms.NumberInput(attrs={'min': 1})
    )

class InquiryForm(forms.Form):
    subject = forms.CharField(label='件名', max_length=100)
    message = forms.CharField(label='内容', widget=forms.Textarea)
    sender = forms.EmailField(label='メールアドレス')
