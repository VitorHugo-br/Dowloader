from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('api/download/', views.start_download, name='start_download'),
    path('api/progress/<str:task_id>/', views.download_progress, name='download_progress'),
    path('api/directory/', views.download_directory, name='download_directory'),
]
