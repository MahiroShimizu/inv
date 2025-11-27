from django.shortcuts import render, redirect
from django.views.generic import ListView, CreateView, FormView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import reverse_lazy
from django.core.mail import send_mail
from django.db.models import Q  # ★ 検索のためにQオブジェクトをインポート

from .models import Item
from .forms import ItemForm, InquiryForm, SignUpForm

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
        # 1. ログインユーザーの在庫のみを抽出（必須）
        queryset = Item.objects.filter(user=self.request.user)
        
        # 2. ★ 検索機能の適用
        query = self.request.GET.get('q') # URLから 'q' パラメータを取得 (例: ?q=りんご)
        if query:
            # 商品名に部分一致、または在庫数に完全一致するアイテムを検索
            queryset = queryset.filter(
                Q(name__icontains=query) | 
                Q(quantity__exact=query)
            )

        # 3. ★ ソート機能の適用
        # 'sort' パラメータを取得。デフォルトは新しい順 ('-created_at')
        sort_by = self.request.GET.get('sort', '-created_at') 
        
        # 悪意のあるパラメータを防ぐため、許可されたフィールドのみソート
        allowed_sort_fields = ['name', 'quantity', 'price', 'created_at', '-name', '-quantity', '-price', '-created_at']
        
        if sort_by in allowed_sort_fields:
            queryset = queryset.order_by(sort_by)

        return queryset
    
    def get_context_data(self, **kwargs):
        # ★ 検索クエリとソート状態をテンプレートに渡す（フォーム値保持とソートリンク作成のため）
        context = super().get_context_data(**kwargs)
        context['query'] = self.request.GET.get('q', '')
        context['sort'] = self.request.GET.get('sort', '-created_at')
        return context

class ItemCreateView(LoginRequiredMixin, CreateView):
    model = Item
    form_class = ItemForm
    template_name = 'inventory/item_form.html'
    success_url = reverse_lazy('item_list')

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)

class InquiryView(FormView):
    template_name = 'inventory/inquiry.html'
    form_class = InquiryForm
    success_url = reverse_lazy('item_list')

    def form_valid(self, form):
        # EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend' の設定により、
        # 開発環境ではコンソールにメール内容が出力されます。
        send_mail(
            subject=form.cleaned_data['subject'],
            message=form.cleaned_data['message'],
            from_email=form.cleaned_data['sender'],
            recipient_list=['admin@example.com'],
        )
        return super().form_valid(form)