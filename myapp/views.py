from django.shortcuts import render
from django.core.validators import URLValidator
from django.core.exceptions import ValidationError

from .services.accessibility import analisar_url

def home(request):

    # Quando o usuário clica em uma aba
    if request.method == 'GET' and request.GET.get('categoria'):

        categoria = request.GET.get('categoria', 'todos')

        url = request.session.get('url_analisada')

        if url:
            resultados = analisar_url(url)

            if categoria != 'todos':
                resultados = [
                    resultado
                    for resultado in resultados
                    if resultado.get('deficiencia') == categoria
                ]

            return render(request, 'resultados.html', {
                'url': url,
                'resultados': resultados,
                'categoria_atual': categoria,
            })

    # Quando o usuário envia uma nova URL
    if request.method == 'POST':

        url = request.POST.get('url')

        validator = URLValidator()

        try:
            validator(url)

            resultados = analisar_url(url)

            # Guarda a URL para podermos usar nas abas
            request.session['url_analisada'] = url

            return render(request, 'resultados.html', {
                'url': url,
                'resultados': resultados,
                'categoria_atual': 'todos',
            })

        except ValidationError:
            return render(request, 'index.html', {
                'erro': 'Informe uma URL válida.',
            })

    return render(request, 'index.html')
