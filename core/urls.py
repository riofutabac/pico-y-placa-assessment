from django.urls import path
from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("api/check/", views.api_check, name="api_check"),
]
