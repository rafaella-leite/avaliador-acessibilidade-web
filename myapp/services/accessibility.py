import requests
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
import base64


def analisar_html(html):
    soup = BeautifulSoup(html, "html.parser")
    resultados = []

    # Verificação 1: idioma do documento
    html_tag = soup.find("html")

    if not html_tag or not html_tag.get("lang"):
        resultados.append({
            "tipo": "problema_automatico",
            "problema": "Documento sem atributo de idioma no <html>",
            "descricao": (
                "O idioma principal da página deve ser identificado "
                "no código HTML para que tecnologias assistivas "
                "possam interpretar corretamente o conteúdo."
            ),
            "criterio_wcag": "3.1.1",
            "nivel": "A: Requisitos fundamentais",
            "afetados": (
                "Principalmente pessoas com deficiência visual "
                "e usuários de tecnologias assistivas."
            ),
            "deficiencia": "visao",
            "elemento": "<html>",
            "solucao": '<html lang="pt-BR">',
            "seletor": "html",
            "visualizavel": True,
        })

    # Verificação 2: título do documento
    titulo = soup.find("title")

    if not titulo or not titulo.get_text(strip=True):
        resultados.append({
            "tipo": "problema_automatico",
            "problema": "Página sem título",
            "descricao": (
                "As páginas da Web devem ter títulos que "
                "descrevam seu tópico ou finalidade."
            ),
            "criterio_wcag": "2.4.2",
            "nivel": "A: Requisitos fundamentais",
            "afetados": (
                "Pessoas que utilizam tecnologias assistivas, "
                "como leitores de tela."
            ),
            "deficiencia": "visao",
            "elemento": "<title>",
            "solucao": "<title>TÍTULO DESCRITIVO DA PÁGINA</title>",
            "seletor": None,
            "visualizavel": False,
        })

    # Verificação 3: imagens sem atributo alt
    imagens = soup.find_all("img")
    indice_imagem = 0

    for imagem in imagens:
        if not imagem.has_attr("alt"):
            indice_imagem += 1

            resultados.append({
                "tipo": "problema_automatico",
                "problema": "Imagem sem descrição alternativa",
                "descricao": (
                    "Conteúdos que não são texto precisam ter "
                    "uma alternativa em texto quando necessária "
                    "para transmitir seu propósito ou informação."
                ),
                "criterio_wcag": "1.1.1",
                "nivel": "A: Requisitos fundamentais",
                "afetados": (
                    "Pessoas que não conseguem perceber "
                    "visualmente o conteúdo."
                ),
                "deficiencia": "visao",
                "elemento": str(imagem),
                "solucao": (
                    f'<img src="{imagem.get("src", "")}" '
                    'alt="DESCRIÇÃO_DA_IMAGEM">'
                ),
                "seletor": "img:not([alt])",
                "indice_elemento": indice_imagem - 1,
                "visualizavel": True,
            })

    # Verificação 4: campos de formulário sem identificação
    campos = soup.find_all(["input", "select", "textarea"])

    for campo in campos:

        tipo = campo.get("type", "").lower()

        # Campos que não representam entrada de dados do usuário.
        if tipo in ["hidden", "submit", "reset", "button", "image"]:
            continue

        identificador = campo.get("id")

        label_associado = False

        # Verifica se existe um label associado pelo atributo for.
        if identificador:
            label_associado = soup.find(
                "label",
                attrs={"for": identificador}
            ) is not None

        # Verifica se o próprio campo está dentro de um label.
        if campo.find_parent("label"):
            label_associado = True

        # Verifica nomes acessíveis fornecidos por ARIA.
        possui_aria_label = bool(campo.get("aria-label", "").strip())
        possui_aria_labelledby = bool(
            campo.get("aria-labelledby", "").strip()
        )

        if not (
            label_associado
            or possui_aria_label
            or possui_aria_labelledby
        ):
            resultados.append({
                "tipo": "problema_automatico",
                "problema": "Campo de formulário sem identificação",
                "descricao": (
                    "Campos de entrada devem possuir rótulos ou "
                    "instruções que permitam identificar sua finalidade."
                ),
                "criterio_wcag": "3.3.2",
                "nivel": "A: Requisitos fundamentais",
                "afetados": (
                    "Principalmente pessoas que utilizam leitores "
                    "de tela e pessoas com dificuldades cognitivas."
                ),
                "deficiencia": "cognitiva",
                "elemento": str(campo),
                "solucao": (
                    '<label for="campo-id">Nome do campo</label> '
                    '<input id="campo-id" type="text">'
                ),
                "seletor": (
                    f'#{identificador}'
                    if identificador
                    else None
                ),
                "visualizavel": bool(identificador),
            })


    # Verificação 5: links sem nome acessível
    links = soup.find_all("a", href=True)

    for indice_link, link in enumerate(links):

        texto = link.get_text(strip=True)

        aria_label = link.get("aria-label", "").strip()

        aria_labelledby = link.get("aria-labelledby", "").strip()

        # Verifica se alguma imagem dentro do link possui alt.
        imagem_com_alt = any(
            imagem.has_attr("alt")
            for imagem in link.find_all("img")
        )

        # Verifica se os elementos referenciados por aria-labelledby
        # possuem texto.
        texto_rotulado = False

        if aria_labelledby:
            for identificador in aria_labelledby.split():
                elemento_rotulo = soup.find(id=identificador)

                if elemento_rotulo and elemento_rotulo.get_text(strip=True):
                    texto_rotulado = True
                    break

        if not (
            texto
            or aria_label
            or texto_rotulado
            or imagem_com_alt
        ):
            resultados.append({
                "tipo": "problema_automatico",
                "problema": "Link sem nome acessível",
                "descricao": (
                    "Links devem apresentar um nome acessível "
                    "que permita identificar sua finalidade."
                ),
                "criterio_wcag": "2.4.4",
                "nivel": "A: Requisitos fundamentais",
                "afetados": (
                    "Pessoas que utilizam leitores de tela "
                    "e navegam por links."
                ),
                "deficiencia": "visao",
                "elemento": str(link),
                "solucao": (
                    '<a href="/pagina">Descrição da finalidade do link</a>'
                ),
                "seletor": "a[href]",
                "indice_elemento": indice_link,
                "visualizavel": True,
            })

    return resultados


def capturar_pagina(url, resultados):

    with sync_playwright() as playwright:

        navegador = playwright.chromium.launch(headless=True)

        pagina = navegador.new_page(
            viewport={"width": 1366, "height": 768},
            device_scale_factor=1,
        )

        try:
            pagina.goto(
                url,
                wait_until="networkidle",
                timeout=30000,
            )

                        # Verificação 6: elementos interativos pequenos
            elementos_pequenos = pagina.evaluate("""
                () => {
                    const seletores = [
                        'a[href]',
                        'button',
                        'input:not([type="hidden"])',
                        'select',
                        'textarea',
                        '[role="button"]',
                        '[role="link"]'
                    ].join(',');

                    const elementos = Array.from(
                        document.querySelectorAll(seletores)
                    );

                    return elementos
                        .map((elemento, indice) => {
                            const rect = elemento.getBoundingClientRect();

                            return {
                                indice: indice,
                                largura: rect.width,
                                altura: rect.height,
                                html: elemento.outerHTML
                            };
                        })
                        .filter(elemento =>
                            elemento.largura > 0 &&
                            elemento.altura > 0 &&
                            (
                                elemento.largura < 24 ||
                                elemento.altura < 24
                            )
                        );
                }
            """)

            for item in elementos_pequenos:

                resultados.append({
                    "tipo": "possivel_problema",
                    "problema": (
                        "Elemento interativo com área de "
                        "alvo inferior a 24 pixels"
                    ),
                    "descricao": (
                        "O elemento possui dimensões inferiores "
                        "ao mínimo de 24 por 24 pixels CSS. "
                        "É necessário verificar as exceções "
                        "previstas no critério WCAG 2.5.8."
                    ),
                    "criterio_wcag": "2.5.8",
                    "nivel": "AA: Acessibilidade aprimorada",
                    "afetados": (
                        "Pessoas com limitações motoras e usuários "
                        "que apresentam dificuldade de precisão "
                        "nos movimentos."
                    ),
                    "deficiencia": "motor",
                    "elemento": item["html"],
                    "solucao": (
                        "Ajustar a área interativa para atender "
                        "ao tamanho mínimo de 24 por 24 pixels CSS, "
                        "ou verificar se alguma exceção do critério "
                        "é aplicável."
                    ),
                    "seletor": (
                        'a[href], button, '
                        'input:not([type="hidden"]), '
                        'select, textarea, '
                        '[role="button"], [role="link"]'
                    ),
                    "indice_elemento": item["indice"],
                    "visualizavel": True,
                })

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

            # Obtém as coordenadas dos elementos encontrados.
            for resultado in resultados:

                seletor = resultado.get("seletor")

                if not seletor:
                    resultado["coordenadas"] = None
                    continue

                try:
                    elementos = pagina.locator(seletor)

                    indice = resultado.get("indice_elemento", 0)

                    if indice >= elementos.count():
                        resultado["coordenadas"] = None
                        continue

                    elemento = elementos.nth(indice)

                    coordenadas = elemento.evaluate("""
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

                    resultado["coordenadas"] = coordenadas

                except Exception:
                    resultado["coordenadas"] = None

            navegador.close()

            return {
                "imagem": base64.b64encode(imagem).decode("utf-8"),
                "largura": dimensoes["largura"],
                "altura": dimensoes["altura"],
            }

        except Exception:
            navegador.close()
            return None


def analisar_url(url):
    try:
        resposta = requests.get(
            url,
            timeout=10,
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
            "elemento": "",
            "solucao": "",
            "coordenadas": None,
            "visualizavel": False,
        }], None
