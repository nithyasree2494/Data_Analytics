from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('pandas/', views.pandas_page, name='pandas'),
    path('numpy/', views.numpy_page, name='numpy'),
    path('matplotlib/', views.matplotlib_page, name='matplotlib'),
]