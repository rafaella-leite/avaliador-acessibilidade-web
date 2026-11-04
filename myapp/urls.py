
from django.urls import path
from .views import home, sobre_acessibilidade

urlpatterns = [
    path("", home, name="home"),
    path(
        "sobre-acessibilidade/",
        sobre_acessibilidade,
        name="sobre_acessibilidade"
    ),
]
