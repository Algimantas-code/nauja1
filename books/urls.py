from django.urls import path
from django.contrib.auth.views import LoginView, LogoutView
from . import views
from .views import BookListView, BookDetailView

urlpatterns = [
    path("", BookListView.as_view(), name="book_list"),
    path("register/", views.register, name='register'),
    path("<int:pk>/book/", BookDetailView.as_view(), name="book_detail"),
    path('prisijungti/', LoginView.as_view(template_name='prisijungti.html'), name='prisijungti'),
    path('atsijungti/', LogoutView.as_view(next_page=''), name='atsijungti'),
    path("search/", views.search, name='search'),
]
