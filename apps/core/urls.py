from django.urls import path

from . import views

app_name = "core"

urlpatterns = [
    path("", views.home, name="home"),
    path("curriculo/", views.curriculo, name="curriculo"),
    path("sobre/", views.sobre, name="sobre"),
    path("competencias/", views.competencias, name="competencias"),
    path("projetos/", views.projetos, name="projetos"),
    path("projetos/<slug:slug>/", views.projeto, name="projeto"),
    path("experiencias/", views.experiencias, name="experiencias"),
    path("formacao/", views.formacao, name="formacao"),
    path("contato/", views.contato, name="contato"),
]
