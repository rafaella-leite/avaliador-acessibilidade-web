from django.contrib import admin
from django.urls import include, path
from django.shortcuts import render

def home(request):
    return render(request, 'index.html')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('myapp.urls')),
]
