# ll1_app/urls.py

from django.urls import path
from . import views

urlpatterns = [
    path('', views.ll1_checker_view, name='ll1_checker'),
]