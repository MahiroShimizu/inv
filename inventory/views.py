from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, CreateView, FormView, View #Viewをインポート
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import reverse_lazy
from django.core.mail import send_mail
from django.contrib import messages #メッセージフレームワークをインポート

from .models import Item
#formsからTakeOutFormをインポート
from .forms import ItemForm, InquiryForm, SignUpForm, TakeOutForm 

class SignUpView(CreateView):
    form_class = SignUpForm
    template_name = 'inventory/signup.html'
    success_url = reverse_lazy('login')

class CustomLoginView(LoginView):
    template_name = 'inventory/login.html'

class CustomLogoutView(LogoutView):
    next_page = 'login'

class ItemListView(LoginRequiredMixin, ListView):
    model = Item
    template_name = 'inventory/item_list.html'
    context_object_name = 'items'

    def get_queryset(self):
        queryset = Item.objects.filter(user=self.request.user)
        
        query = self.request.GET.get('q')
        if query:
            queryset = queryset.filter(name__icontains=query)

        queryset = queryset.order_by('-created_at')
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['query'] = self.request.GET.get('q', '')
        return context

class ItemCreateView(LoginRequiredMixin, CreateView):
    model = Item
    form_class = ItemForm
    template_name = 'inventory/item_form.html'
    success_url = reverse_lazy('item_list')

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)

#在庫出庫機能のビューを追加
class ItemTakeOutView(LoginRequiredMixin, View):
    def get(self, request, pk):
        item = get_object_or_404(Item, pk=pk, user=request.user)
        form = TakeOutForm()
        return render(request, 'inventory/item_takeout.html', {'item': item, 'form': form})

    def post(self, request, pk):
        item = get_object_or_404(Item, pk=pk, user=request.user)
        form = TakeOutForm(request.POST)

        if form.is_valid():
            take_out_quantity = form.cleaned_data['take_out_quantity']

            # 在庫チェック:在庫が出庫数量以上あるか
            if item.quantity >= take_out_quantity:
                item.quantity -= take_out_quantity
                item.save()
                messages.success(request, f'{item.name} を {take_out_quantity} 個出庫しました。')
                return redirect('item_list')
            else:
                form.add_error('take_out_quantity', f'在庫が不足しています。（現在：{item.quantity}個）')
        
        #エラーがある場合はフォームを再表示
        return render(request, 'inventory/item_takeout.html', {'item': item, 'form': form})

class InquiryView(FormView):
    template_name = 'inventory/inquiry.html'
    form_class = InquiryForm
    success_url = reverse_lazy('item_list')

    def form_valid(self, form):
        send_mail(
            subject=form.cleaned_data['subject'],
            message=form.cleaned_data['message'],
            from_email=form.cleaned_data['sender'],
            recipient_list=['kmm2559383@stu.o-hara.ac.jp'],
        )
        return super().form_valid(form)