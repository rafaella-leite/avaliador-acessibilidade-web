from django.urls import path
from .views import baixar_relatorio_pdf

from .views import (
    home,
    sobre_acessibilidade,
    como_funciona,
    sobre_projeto,
    baixar_relatorio_pdf,
)

urlpatterns = [
    path("", home, name="home"),

    path(
        "sobre-acessibilidade/",
        sobre_acessibilidade,
        name="sobre_acessibilidade"
    ),

    path(
        "como-funciona/",
        como_funciona,
        name="como_funciona"
    ),

    path(
        "sobre-projeto/",
        sobre_projeto,
        name="sobre_projeto"
    ),

    path(
        "baixar-relatorio/",
        baixar_relatorio_pdf,
        name="baixar_relatorio"
    ),
]
