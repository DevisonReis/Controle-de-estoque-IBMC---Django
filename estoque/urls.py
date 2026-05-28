from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),

    path('produto/novo/', views.cadastrar_produto, name='cadastrar_produto'),
    path('produto/<int:pk>/editar/', views.editar_produto, name='editar_produto'),
    path('produto/<int:pk>/excluir/', views.excluir_produto, name='excluir_produto'),

    path('congregacoes/', views.congregacoes, name='congregacoes'),

    path('montar-cestas/', views.montar_cestas, name='montar_cestas'),
    path('distribuir/', views.distribuir, name='distribuir'),
    path('cestas-montadas/', views.cestas_montadas, name='cestas_montadas'),
    path('excel/', views.exportar_excel, name='excel'),
    path('pdf/', views.exportar_pdf, name='pdf'),
]