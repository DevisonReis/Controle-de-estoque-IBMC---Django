from django import forms
from .models import Produto, Congregacao


class ProdutoForm(forms.ModelForm):
    class Meta:
        model = Produto
        fields = '__all__'

        widgets = {
            'data_validade': forms.DateInput(attrs={'type': 'date'}),
            'observacoes': forms.Textarea(attrs={'rows': 3})
        }


class CongregacaoForm(forms.ModelForm):
    class Meta:
        model = Congregacao
        fields = '__all__'