from django.urls import path

from . import views

urlpatterns = [
    path("", views.islem_kaydi, name="islem_kaydi"),
    path("csv/", views.islem_kaydi_csv, name="islem_kaydi_csv"),
]
