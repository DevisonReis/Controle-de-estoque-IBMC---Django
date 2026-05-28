from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum
from django.http import HttpResponse

from .models import Produto, Congregacao, Distribuicao, MontagemCesta
from .forms import ProdutoForm, CongregacaoForm
from .utils import gerar_excel, gerar_pdf


@login_required
def dashboard(request):
    produtos = Produto.objects.all()

    estoque_baixo = Produto.objects.filter(quantidade__lte=10)

    total_produtos = produtos.count()
    total_itens = produtos.aggregate(Sum('quantidade'))['quantidade__sum'] or 0
    total_distribuicoes = Distribuicao.objects.count()
    total_montagens = MontagemCesta.objects.count()

    distribuicoes = Distribuicao.objects.all()

    context = {
        'produtos': produtos,
        'estoque_baixo': estoque_baixo,
        'total_produtos': total_produtos,
        'total_itens': total_itens,
        'total_distribuicoes': total_distribuicoes,
        'total_montagens': total_montagens,
        'distribuicoes': distribuicoes,
    }

    return render(request, 'estoque/dashboard.html', context)

@login_required
def cadastrar_produto(request):
    form = ProdutoForm(request.POST or None)

    if form.is_valid():
        form.save()
        messages.success(request, 'Produto cadastrado com sucesso!')
        return redirect('dashboard')

    return render(request, 'estoque/produto_form.html', {'form': form})

@login_required
def editar_produto(request, pk):
    produto = get_object_or_404(Produto, pk=pk)

    form = ProdutoForm(request.POST or None, instance=produto)

    if form.is_valid():
        form.save()
        return redirect('dashboard')

    return render(request, 'estoque/produto_form.html', {'form': form})

@login_required
def excluir_produto(request, pk):
    produto = get_object_or_404(Produto, pk=pk)
    produto.delete()

    messages.success(request, 'Produto excluído!')
    return redirect('dashboard')

@login_required
def congregacoes(request):
    lista = Congregacao.objects.all()

    form = CongregacaoForm(request.POST or None)

    if form.is_valid():
        form.save()
        messages.success(request, 'Congregação cadastrada!')
        return redirect('congregacoes')

    return render(request, 'estoque/congregacoes.html', {
        'form': form,
        'lista': lista
    })

@login_required
def montar_cestas(request):
    if request.method == 'POST':
        qtd_cestas = int(request.POST['qtd_cestas'])
        itens = int(request.POST['itens'])

        total = qtd_cestas * itens

        estoque_total = Produto.objects.aggregate(Sum('quantidade'))['quantidade__sum'] or 0

        if total > estoque_total:
            messages.error(request, 'Estoque insuficiente!')
            return redirect('montar_cestas')

        restante = total

        produtos = Produto.objects.all()

        for produto in produtos:
            if restante <= 0:
                break

            retirar = min(produto.quantidade, restante)

            produto.quantidade -= retirar
            produto.save()

            restante -= retirar

        MontagemCesta.objects.create(
            quantidade_cestas=qtd_cestas,
            itens_por_cesta=itens,
            usuario=request.user.username
        )

        messages.success(request, 'Cestas montadas com sucesso!')

    return render(request, 'estoque/montar_cestas.html')

@login_required
def distribuir(request):
    congregacoes = Congregacao.objects.all()

    if request.method == 'POST':
        Distribuicao.objects.create(
            congregacao_id=request.POST['congregacao'],
            quantidade=request.POST['quantidade'],
            responsavel=request.POST['responsavel'],
            observacoes=request.POST['observacoes']
        )

        messages.success(request, 'Distribuição registrada!')
        return redirect('dashboard')

    return render(request, 'estoque/distribuir.html', {
        'congregacoes': congregacoes
    })

@login_required
def exportar_excel(request):
    produtos = Produto.objects.all()
    gerar_excel(produtos)

    response = HttpResponse(open('relatorio.xlsx', 'rb').read())
    response['Content-Disposition'] = 'attachment; filename=relatorio.xlsx'

    return response

@login_required
def exportar_pdf(request):
    produtos = Produto.objects.all()
    gerar_pdf(produtos)

    response = HttpResponse(open('relatorio.pdf', 'rb').read())
    response['Content-Disposition'] = 'attachment; filename=relatorio.pdf'

    return response