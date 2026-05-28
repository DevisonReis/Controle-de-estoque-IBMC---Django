from django.contrib import admin
from .models import Produto, Congregacao, Distribuicao, MontagemCesta

admin.site.register(Produto)
admin.site.register(Congregacao)
admin.site.register(Distribuicao)
admin.site.register(MontagemCesta)