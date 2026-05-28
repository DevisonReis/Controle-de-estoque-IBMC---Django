import pandas as pd
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet


def gerar_excel(produtos, caminho='relatorio.xlsx'):
    dados = []

    for p in produtos:
        dados.append({
            'Produto': p.nome,
            'Quantidade': p.quantidade,
            'Validade': p.data_validade
        })

    df = pd.DataFrame(dados)
    df.to_excel(caminho, index=False)



def gerar_pdf(produtos, caminho='relatorio.pdf'):
    doc = SimpleDocTemplate(caminho)
    styles = getSampleStyleSheet()
    elementos = []

    elementos.append(Paragraph('Relatório de Estoque', styles['Title']))
    elementos.append(Spacer(1, 12))

    for p in produtos:
        texto = f'{p.nome} - {p.quantidade} - {p.data_validade}'
        elementos.append(Paragraph(texto, styles['BodyText']))

    doc.build(elementos)