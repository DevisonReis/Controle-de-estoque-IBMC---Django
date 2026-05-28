from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum
from django.http import HttpResponse

from .models import Produto, Congregacao, Distribuicao, MontagemCesta, ItemMontagem
from .forms import ProdutoForm, CongregacaoForm
from .utils import gerar_excel, gerar_pdf

from collections import defaultdict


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
    produtos = Produto.objects.all()

    if request.method == 'POST':
        qtd_cestas = int(request.POST['qtd_cestas'])

        produtos_ids = request.POST.getlist('produtos')

        produtos_selecionados = Produto.objects.filter(
            id__in=produtos_ids
        )

        if not produtos_selecionados.exists():
            messages.error(
                request,
                'Selecione ao menos um produto!'
            )
            return redirect('montar_cestas')

        for produto in produtos_selecionados:

            if produto.quantidade < qtd_cestas:
                messages.error(
                    request,
                    f'Estoque insuficiente para {produto.nome}'
                )
                return redirect('montar_cestas')

        montagem = MontagemCesta.objects.create(
            quantidade_cestas=qtd_cestas,
            usuario=request.user.username
        )

        for produto in produtos_selecionados:

            produto.quantidade -= qtd_cestas
            produto.save()

            ItemMontagem.objects.create(
                montagem=montagem,
                produto=produto,
                quantidade=qtd_cestas
            )

        messages.success(
            request,
            'Cestas montadas com sucesso!'
        )

        return redirect('cestas_montadas')

    return render(request, 'estoque/montar_cestas.html', {
        'produtos': produtos
    })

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
def cestas_montadas(request):

    montagens = (
        MontagemCesta.objects
        .prefetch_related('itens__produto')
        .order_by('-data')
    )

    estrutura = defaultdict(
        lambda: defaultdict(list)
    )

    for montagem in montagens:

        ano = montagem.data.year
        mes = montagem.data.strftime('%B')

        estrutura[ano][mes].append(montagem)

    return render(
        request,
        'estoque/cestas_montadas.html',
        {
            'estrutura': dict(estrutura)
        }
    )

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