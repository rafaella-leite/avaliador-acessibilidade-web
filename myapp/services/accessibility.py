import base64
import requests
import traceback

from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

GRAVIDADE_POR_CRITERIO = {
    "1.1.1": "alta",
    "2.4.2": "media",
    "3.1.1": "media",
    "3.3.2": "alta",
    "2.4.4": "alta",
    "2.5.8": "media",
}

def criar_resultado(
    criterio,
    problema,
    descricao,
    nivel,
    elemento="",
    solucao="",
    seletor=None,
    indice=None,
    tipo="problema_automatico",
    visualizavel=False,
):
    explicacao = EXPLICACOES_WCAG.get(str(criterio), {})

    # Possíveis problemas precisam de validação humana.
    classificacao_pendente = tipo == "possivel_problema"

    gravidade = (
        None
        if classificacao_pendente
        else GRAVIDADE_POR_CRITERIO.get(str(criterio), "baixa")
    )

    resultado = {
        "tipo": tipo,
        "problema": problema,
        "descricao": descricao,
        "criterio_wcag": criterio,
        "nivel": nivel,
        "gravidade": gravidade,
        "classificacao_pendente": classificacao_pendente,
        "afetados": explicacao.get("afetados", ""),
        "deficiencia": "diversas",
        "elemento": elemento,
        "solucao": solucao,
        "seletor": seletor,
        "visualizavel": visualizavel,
        "coordenadas": None,
        "o_que_exige": explicacao.get("exige", ""),
        "importancia": explicacao.get("importancia", ""),
        "impacto_pessoas": explicacao.get("impacto", ""),
        "publico_afetado": explicacao.get("afetados", ""),
    }

    if indice is not None:
        resultado["indice_elemento"] = indice

    return resultado



def analisar_html(html):
    soup = BeautifulSoup(html, "html.parser")
    resultados = []

    # 3.1.1 — Idioma da página
    html_tag = soup.find("html")

    if not html_tag or not html_tag.get("lang", "").strip():
        resultados.append(criar_resultado(
            "3.1.1",
            "Documento sem idioma definido",
            "O idioma principal da página deve ser identificado no HTML.",
            "A",
            "<html>",
            '<html lang="pt-BR">',
            "html",
            visualizavel=True,
        ))

    # 2.4.2 — Página com título
    titulo = soup.find("title")

    if not titulo or not titulo.get_text(strip=True):
        resultados.append(criar_resultado(
            "2.4.2",
            "Página sem título",
            "A página deve possuir um título que descreva seu tópico ou finalidade.",
            "A",
            "<title>",
            "<title>Título descritivo da página</title>",
        ))

    # 1.1.1 — Conteúdo não textual
    for indice, imagem in enumerate(soup.find_all("img")):
        if not imagem.has_attr("alt"):
            resultados.append(criar_resultado(
                "1.1.1",
                "Imagem sem atributo alt",
                "A imagem não possui alternativa textual. É necessário avaliar se ela é informativa ou decorativa.",
                "A",
                str(imagem),
                '<img src="imagem.jpg" alt="Descrição da imagem">',
                "img",
                indice,
                visualizavel=True,
            ))

    # 3.3.2 — Rótulos ou instruções
    campos = soup.find_all(["input", "select", "textarea"])

    for indice, campo in enumerate(campos):
        tipo_campo = (campo.get("type") or "").lower()

        if tipo_campo in ["hidden", "submit", "reset", "button", "image"]:
            continue

        identificador = campo.get("id")

        label = (
            soup.find("label", attrs={"for": identificador})
            if identificador else None
        )

        label_valido = (
            label is not None
            and bool(label.get_text(strip=True))
        )

        label_interno = campo.find_parent("label")

        aria_label = (campo.get("aria-label") or "").strip()

        referencias = (campo.get("aria-labelledby") or "").split()

        labelledby_valido = any(
            soup.find(id=ref)
            and soup.find(id=ref).get_text(strip=True)
            for ref in referencias
        )

        if not (
            label_valido
            or label_interno
            or aria_label
            or labelledby_valido
        ):
            resultados.append(criar_resultado(
                "3.3.2",
                "Campo sem rótulo identificável",
                "Não foi encontrado um rótulo textual ou nome ARIA identificável. A adequação das instruções também precisa ser avaliada.",
                "A",
                str(campo),
                '<label for="email">E-mail</label><input id="email" type="email">',
                f"#{identificador}" if identificador else None,
                visualizavel=bool(identificador),
            ))

    # 2.4.4 — Finalidade do link
    links = soup.find_all("a", href=True)

    for indice, link in enumerate(links):
        texto = link.get_text(" ", strip=True)
        aria_label = (link.get("aria-label") or "").strip()

        referencias = (link.get("aria-labelledby") or "").split()

        texto_referenciado = any(
            soup.find(id=ref)
            and soup.find(id=ref).get_text(strip=True)
            for ref in referencias
        )

        imagem_com_alt = any(
            (imagem.get("alt") or "").strip()
            for imagem in link.find_all("img")
        )

        svg_com_nome = any(
            svg.get("aria-label")
            or svg.find("title")
            for svg in link.find_all("svg")
        )

        if not (
            texto
            or aria_label
            or texto_referenciado
            or imagem_com_alt
            or svg_com_nome
        ):
            resultados.append(criar_resultado(
                "2.4.4",
                "Link sem nome acessível identificável",
                "Não foi identificado texto ou alternativa textual que permita compreender a finalidade do link.",
                "A",
                str(link),
                '<a href="/destino">Descrição da finalidade do link</a>',
                "a[href]",
                indice,
                visualizavel=True,
            ))

    # 1.3.1 — Informações e relações
    if soup.body:
        if not soup.body.find(["h1", "h2", "h3", "h4", "h5", "h6"]):
            resultados.append(criar_resultado(
                "1.3.1",
                "Possível ausência de estrutura de cabeçalhos",
                "Não foram encontrados cabeçalhos HTML. Verifique se a estrutura semântica da página representa corretamente as relações entre os conteúdos.",
                "A",
                "<body>",
                "Organize o conteúdo utilizando cabeçalhos HTML hierárquicos.",
                tipo="possivel_problema",
            ))

    # 2.5.3 — Rótulo no nome
    for indice, botao in enumerate(soup.find_all("button")):
        texto_visivel = botao.get_text(" ", strip=True)
        nome_acessivel = (botao.get("aria-label") or "").strip()

        if (
            texto_visivel
            and nome_acessivel
            and texto_visivel.casefold() not in nome_acessivel.casefold()
        ):
            resultados.append(criar_resultado(
                "2.5.3",
                "Possível divergência entre rótulo visível e nome acessível",
                "O aria-label não parece conter o texto visível do botão. É necessária validação do nome acessível.",
                "A",
                str(botao),
                "Garanta que o nome acessível contenha o rótulo visível.",
                "button",
                indice,
                tipo="possivel_problema",
                visualizavel=True,
            ))

    return resultados


def capturar_pagina(url, resultados):
    print("DEBUG: ENTROU EM capturar_pagina()", flush=True)
    navegador = None

    print(f"DEBUG: URL RECEBIDA: {url}", flush=True)
    try:
        with sync_playwright() as playwright:
            import os

            print("VERCEL:", os.environ.get("VERCEL"))
            print("PLAYWRIGHT_BROWSERS_PATH:", os.environ.get("PLAYWRIGHT_BROWSERS_PATH"))
            print("INICIANDO CHROMIUM...")

            navegador = playwright.chromium.launch(
                headless=True,
                timeout=30000,
            )

            print("CHROMIUM INICIADO!")

            pagina = navegador.new_page(
                viewport={"width": 1366, "height": 768},
                device_scale_factor=1,
            )

            pagina.goto(
                url,
                wait_until="domcontentloaded",
                timeout=30000,
            )

            # 2.5.8 — Tamanho do alvo mínimo
            seletor = (
                'a[href], button, input:not([type="hidden"]), '
                'select, textarea, [role="button"], [role="link"]'
            )

            elementos = pagina.locator(seletor).evaluate_all("""
                elementos => elementos.map((elemento, indice) => {
                    const rect = elemento.getBoundingClientRect();

                    return {
                        indice,
                        largura: rect.width,
                        altura: rect.height,
                        html: elemento.outerHTML
                    };
                }).filter(item =>
                    item.largura > 0 &&
                    item.altura > 0 &&
                    (item.largura < 24 || item.altura < 24)
                )
            """)

            for item in elementos:
                resultados.append(criar_resultado(
                    "2.5.8",
                    "Possível alvo interativo menor que 24 × 24 pixels",
                    "O elemento possui dimensão inferior a 24 × 24 CSS px. Verifique as exceções previstas na WCAG antes de classificar como falha.",
                    "AA",
                    item["html"],
                    "Aumente a área interativa ou verifique se uma exceção do critério é aplicável.",
                    seletor,
                    item["indice"],
                    tipo="possivel_problema",
                    visualizavel=True,
                ))

            imagem = pagina.screenshot(
                full_page=True,
                type="png",
            )

            dimensoes = pagina.evaluate("""
                () => ({
                    largura: document.documentElement.scrollWidth,
                    altura: document.documentElement.scrollHeight
                })
            """)

            # Coordenadas dos elementos encontrados
            for resultado in resultados:
                seletor_elemento = resultado.get("seletor")

                if not seletor_elemento:
                    continue

                try:
                    elementos_pagina = pagina.locator(seletor_elemento)
                    indice = resultado.get("indice_elemento", 0)

                    if indice >= elementos_pagina.count():
                        continue

                    resultado["coordenadas"] = (
                        elementos_pagina.nth(indice).evaluate("""
                            elemento => {
                                const rect = elemento.getBoundingClientRect();

                                return {
                                    x: rect.left + window.scrollX,
                                    y: rect.top + window.scrollY,
                                    largura: rect.width,
                                    altura: rect.height
                                };
                            }
                        """)
                    )

                except Exception:
                    resultado["coordenadas"] = None

            return {
                "imagem": base64.b64encode(imagem).decode("utf-8"),
                "largura": dimensoes["largura"],
                "altura": dimensoes["altura"],
            }

    except Exception as erro:
        print(f"ERRO AO CAPTURAR PÁGINA: {type(erro).__name__}: {erro}")
        return None

    finally:
        if navegador:
            try:
                navegador.close()
            except Exception:
                pass


def analisar_url(url):
    try:
        resposta = requests.get(
            url,
            timeout=15,
            headers={
                "User-Agent": "AcessoLab-Prototipo-Academico"
            },
        )

        resposta.raise_for_status()

        resultados = analisar_html(resposta.text)

        captura = capturar_pagina(url, resultados)

        return resultados, captura

    except requests.RequestException as erro:
        return [{
            "tipo": "erro",
            "problema": f"Não foi possível acessar a página: {erro}",
            "descricao": "",
            "criterio_wcag": "",
            "nivel": "",
            "afetados": "",
            "deficiencia": "",
            "elemento": "",
            "solucao": "",
            "coordenadas": None,
            "visualizavel": False,
        }], None

EXPLICACOES_WCAG = {
    "1.1.1": {
        "exige": (
            "Imagens que transmitem informações devem possuir "
            "alternativas textuais equivalentes. Imagens decorativas "
            "devem poder ser ignoradas pelas tecnologias assistivas."
        ),
        "importancia": (
            "Permite que informações apresentadas visualmente "
            "também sejam disponibilizadas por leitores de tela."
        ),
        "afetados": (
            "Principalmente pessoas cegas ou com deficiência visual "
            "que utilizam leitores de tela."
        ),
        "impacto": (
            "Sem uma alternativa textual, o leitor de tela pode "
            "anunciar apenas a existência da imagem, sem transmitir "
            "a informação que ela contém."
        ),
    },

    "2.4.2": {
        "exige": (
            "Cada página deve possuir um título que descreva "
            "seu assunto ou finalidade."
        ),
        "importancia": (
            "O título permite identificar a página e diferenciá-la "
            "de outras páginas ou abas abertas."
        ),
        "afetados": (
            "Pessoas cegas, pessoas com baixa visão e pessoas "
            "com dificuldades cognitivas."
        ),
        "impacto": (
            "A ausência de um título descritivo pode dificultar "
            "a identificação da página atual e a navegação entre "
            "diferentes conteúdos."
        ),
    },

    "3.1.1": {
        "exige": (
            "O idioma principal do conteúdo da página deve "
            "ser identificável programaticamente."
        ),
        "importancia": (
            "Tecnologias assistivas utilizam essa informação "
            "para interpretar e pronunciar corretamente o conteúdo."
        ),
        "afetados": (
            "Principalmente pessoas cegas ou com baixa visão "
            "que utilizam leitores de tela."
        ),
        "impacto": (
            "Sem a identificação do idioma, o leitor de tela pode "
            "utilizar regras de pronúncia inadequadas, dificultando "
            "a compreensão das informações."
        ),
    },

    "3.3.2": {
        "exige": (
            "Campos que solicitam informações devem possuir "
            "rótulos ou instruções que permitam compreender "
            "o que precisa ser preenchido."
        ),
        "importancia": (
            "A identificação adequada dos campos ajuda as pessoas "
            "a compreender e preencher formulários corretamente."
        ),
        "afetados": (
            "Pessoas cegas, pessoas com baixa visão e pessoas "
            "com dificuldades cognitivas ou de aprendizagem."
        ),
        "impacto": (
            "A ausência de identificação pode fazer com que "
            "tecnologias assistivas anunciem campos sem explicar "
            "sua finalidade, dificultando o preenchimento."
        ),
    },

    "2.4.4": {
        "exige": (
            "A finalidade de cada link deve poder ser compreendida "
            "pelo texto do link ou pelo seu contexto programaticamente "
            "determinado."
        ),
        "importancia": (
            "Permite identificar o destino ou propósito dos links "
            "antes de acessá-los."
        ),
        "afetados": (
            "Principalmente pessoas cegas ou com baixa visão "
            "que navegam utilizando leitores de tela."
        ),
        "impacto": (
            "Links sem identificação podem ser anunciados sem "
            "informações suficientes sobre seu destino, dificultando "
            "a navegação e a escolha do conteúdo desejado."
        ),
    },

    "2.5.8": {
        "exige": (
            "Os alvos de ponteiro devem possuir pelo menos "
            "24 por 24 pixels CSS, respeitadas as exceções "
            "previstas no critério."
        ),
        "importancia": (
            "Áreas interativas adequadas facilitam a seleção "
            "de botões, links e outros controles."
        ),
        "afetados": (
            "Pessoas com limitações motoras, tremores ou "
            "dificuldades de precisão nos movimentos."
        ),
        "impacto": (
            "Alvos muito pequenos ou próximos podem aumentar "
            "a possibilidade de selecionar o elemento errado "
            "e dificultar a interação com a página."
        ),
    },

    "2.5.3": {
        "exige": (
            "O texto visível do rótulo deve estar incluído "
            "no nome acessível do componente."
        ),
        "importancia": (
            "A correspondência entre o rótulo visível e o nome "
            "acessível permite identificar e acionar componentes "
            "de forma consistente."
        ),
        "afetados": (
            "Pessoas que utilizam reconhecimento de voz "
            "e tecnologias assistivas."
        ),
        "impacto": (
            "A divergência pode dificultar o acionamento de botões "
            "e outros componentes por comandos de voz."
        ),
    },
}

def calcular_iaa(resultados, captura=None):

    # Cinco verificações automáticas executadas no HTML.
    criterios_avaliados = {
        "1.1.1",
        "2.4.2",
        "3.1.1",
        "3.3.2",
        "2.4.4",
    }

    # Identifica critérios que apresentaram falhas automáticas.
    criterios_com_falhas = {
        resultado.get("criterio_wcag")
        for resultado in resultados
        if resultado.get("tipo") == "problema_automatico"
        and resultado.get("criterio_wcag") in criterios_avaliados
    }

    total = len(criterios_avaliados)
    falhas = len(criterios_com_falhas)
    sem_falhas = total - falhas

    nota = round((sem_falhas / total) * 100) if total else None

    if nota is None:
        classificacao = "Nota indisponível"
    elif nota >= 90:
        classificacao = "Excelente resultado"
    elif nota >= 75:
        classificacao = "Bom resultado"
    elif nota >= 50:
        classificacao = "Resultado intermediário"
    elif nota >= 25:
        classificacao = "Resultado baixo"
    else:
        classificacao = "Resultado crítico"

    return {
        "nota": nota,
        "total": total,
        "falhas": falhas,
        "sem_falhas": sem_falhas,
        "classificacao": classificacao,
    }