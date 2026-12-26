from django.urls import path
from . import views
urlpatterns = [
    path("", views.strategies, name='strategies'),
]