from django.db import models
from django.utils import timezone


class Produto(models.Model):
    nome = models.CharField(max_length=100)
    quantidade = models.PositiveIntegerField()
    unidade = models.CharField(max_length=20, default='UN')
    data_validade = models.DateField()
    data_entrada = models.DateField(auto_now_add=True)
    observacoes = models.TextField(blank=True, null=True)

    def status_validade(self):
        dias = (self.data_validade - timezone.now().date()).days

        if dias <= 0:
            return 'bg-red-500 text-white'
        elif dias <= 30:
            return 'bg-orange-400 text-white'
        elif dias <= 60:
            return 'bg-yellow-300'
        return 'bg-green-200'

    def __str__(self):
        return self.nome


class Congregacao(models.Model):
    nome = models.CharField(max_length=100)
    responsavel = models.CharField(max_length=100)
    endereco = models.CharField(max_length=200)
    telefone = models.CharField(max_length=20)
    cidade = models.CharField(max_length=100)
    estado = models.CharField(max_length=100)
    observacoes = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.nome


class MontagemCesta(models.Model):
    quantidade_cestas = models.PositiveIntegerField()
    usuario = models.CharField(max_length=100)
    data = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Montagem {self.id}'


class ItemMontagem(models.Model):
    montagem = models.ForeignKey(
        MontagemCesta,
        on_delete=models.CASCADE,
        related_name='itens'
    )

    produto = models.ForeignKey(Produto, on_delete=models.CASCADE)

    quantidade = models.PositiveIntegerField(default=1)

    def __str__(self):
        return self.produto.nome


class Distribuicao(models.Model):
    congregacao = models.ForeignKey(Congregacao, on_delete=models.CASCADE)
    quantidade = models.PositiveIntegerField()
    responsavel = models.CharField(max_length=100)
    observacoes = models.TextField(blank=True, null=True)
    data = models.DateTimeField(auto_now_add=True)