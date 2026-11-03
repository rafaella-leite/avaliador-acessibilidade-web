import requests
from bs4 import BeautifulSoup

def analisar_html(html):
    soup = BeautifulSoup(html, "html.parser")
    resultados = []
    
    #Verificação 1: idioma do documento
    html_tag = soup.find("html")

    if not html_tag or not html_tag.get("lang"):
        resultados.append({
            "tipo": "problema_automatico",
            "problema": "Documento sem atributo de idioma no <html>",
            "descricao": "O idioma principal da página deve ser identificado no código HTML para que tecnologias assistivas possam interpretar e apresentar corretamente o conteúdo.",
            "criterio_wcag": "3.1.1",
            "nivel": "A: Requisitos fundamentais",
            "afetados": "Principalmente pessoas com deficiência visual e usuários de tecnologias assistivas",
            "deficiencia": "visao",
            "elemento": "<html>",
            "solucao": f'<html lang="pt-BR">',
        })

    #Verificação 2: título do documento
    titulo = soup.find("title")

    if not titulo or not titulo.get_text(strip=True):
        resultados.append({
            "tipo": "problema_automatico",
            "problema": "Página sem título",
            "descricao": "As páginas da Web devem ter títulos que descrevam seu tópico ou finalidade.",
            "criterio_wcag": "2.4.2",
            "nivel": "A: Requisitos fundamentais",
            "afetados": "Pessoas que não conseguem identificar visualmente o conteúdo da página e utilizam tecnologias assistivas, como leitores de tela.",
            "deficiencia": "visao",
            "elemento": "<title>",
            "solucao": "<title>TÍTULO DESCRITIVO DA PÁGINA</title>",
        })

    #Verificação 3: imagens sem atributo alt
    imagens = soup.find_all("img")

    for imagem in imagens:
        if not imagem.has_attr("alt"):
            resultados.append({
                "tipo": "problema_automatico",
                "problema": "Imagem sem descrição alternativa",
                "descricao": "Conteúdos que não são texto precisam ter uma alternativa em texto quando essa alternativa for necessária para transmitir seu propósito ou informação.",
                "criterio_wcag": "1.1.1",
                "nivel": "A: Requisitos fundamentais",
                "afetados": "Pessoas que não conseguem perceber visualmente o conteúdo",
                "deficiencia": "visao",
                "elemento": str(imagem),
                "solucao": f'<img src="{imagem.get("src", "")}" alt="DESCRIÇÃO_DA_IMAGEM">',
            })


    return resultados

def analisar_url(url):
    try:
        resposta = requests.get(url, timeout=10)
        resposta.raise_for_status()

        return analisar_html(resposta.text)

    except requests.RequestException as erro:
        return [{
            "tipo": "erro",
            "problema": f"Não foi possível acessar a página: {erro}",
            "criterio_wcag": "",
            "elemento": "",
        }]