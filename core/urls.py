from django.urls import path
from .views import DashboardView, PublicHomeView

urlpatterns = [
    path('', PublicHomeView.as_view(), name='public-home'),
    path('backoffice/', DashboardView.as_view(), name='dashboard'),
]
