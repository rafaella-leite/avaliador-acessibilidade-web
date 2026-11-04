
from django.shortcuts import render
from django.core.validators import URLValidator
from django.core.exceptions import ValidationError

from .services.accessibility import analisar_url


def home(request):

    # Recupera a análise quando uma categoria é selecionada.
    if request.method == 'GET' and request.GET.get('categoria'):

        categoria = request.GET.get('categoria', 'todos')

        url = request.session.get('url_analisada')

        if url:
            resultados, captura = analisar_url(url)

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
                'captura': captura,
            })

    # Recebe uma nova URL.
    if request.method == 'POST':

        url = request.POST.get('url')

        validator = URLValidator()

        try:
            validator(url)

            resultados, captura = analisar_url(url)

            request.session['url_analisada'] = url

            return render(request, 'resultados.html', {
                'url': url,
                'resultados': resultados,
                'categoria_atual': 'todos',
                'captura': captura,
            })

        except ValidationError:
            return render(request, 'index.html', {
                'erro': 'Informe uma URL válida.',
            })

    return render(request, 'index.html')


def sobre_acessibilidade(request):
    criterios = [
        {
            "codigo": "1.1.1",
            "nivel": "A",
            "nome": "Conteúdo não textual",
            "descricao": "Todo conteúdo não textual apresentado ao usuário deve possuir uma alternativa em texto que transmita sua finalidade, com exceções previstas no critério.",
            "importancia": "Permite que pessoas que não conseguem perceber imagens ou outros conteúdos visuais tenham acesso às informações por tecnologias assistivas.",
            "avaliacao": "Verifique se imagens, ícones e outros conteúdos não textuais possuem alternativas adequadas ao seu propósito. Imagens decorativas podem utilizar alt vazio.",
        },
        {
            "codigo": "1.2.1",
            "nivel": "A",
            "nome": "Apenas áudio e apenas vídeo (pré-gravado)",
            "descricao": "Conteúdos de áudio ou vídeo pré-gravados devem possuir alternativas equivalentes, conforme o tipo de mídia.",
            "importancia": "Garante acesso às informações para pessoas surdas ou com deficiência auditiva e para pessoas que não conseguem perceber conteúdo visual.",
            "avaliacao": "Verifique a existência de alternativas em texto para áudio e de alternativas adequadas para vídeos sem áudio.",
        },
        {
            "codigo": "1.2.2",
            "nivel": "A",
            "nome": "Legendas (pré-gravadas)",
            "descricao": "Vídeos pré-gravados com áudio devem oferecer legendas sincronizadas, exceto nas situações previstas pelo critério.",
            "importancia": "Torna as informações sonoras disponíveis para pessoas surdas ou com perda auditiva.",
            "avaliacao": "Confira se as legendas apresentam falas, identificação de quem fala e sons importantes, de forma sincronizada.",
        },
        {
            "codigo": "1.2.3",
            "nivel": "A",
            "nome": "Audiodescrição ou alternativa de mídia",
            "descricao": "Vídeos pré-gravados devem oferecer audiodescrição ou uma alternativa de mídia equivalente, conforme as condições do critério.",
            "importancia": "Permite que pessoas cegas ou com deficiência visual compreendam informações visuais importantes do vídeo.",
            "avaliacao": "Verifique se informações visuais essenciais, que não estão presentes no áudio original, são disponibilizadas por audiodescrição ou alternativa equivalente.",
        },
        {
            "codigo": "1.2.4",
            "nivel": "AA",
            "nome": "Legendas (ao vivo)",
            "descricao": "Áudio de conteúdos de mídia sincronizada transmitidos ao vivo deve possuir legendas.",
            "importancia": "Permite acompanhar transmissões ao vivo por pessoas surdas ou com deficiência auditiva.",
            "avaliacao": "Verifique se transmissões ao vivo com áudio possuem legendas sincronizadas.",
        },
        {
            "codigo": "1.2.5",
            "nivel": "AA",
            "nome": "Audiodescrição (pré-gravada)",
            "descricao": "Vídeos pré-gravados devem disponibilizar audiodescrição para informações visuais importantes.",
            "importancia": "Oferece às pessoas com deficiência visual acesso a informações visuais necessárias para compreender o vídeo.",
            "avaliacao": "Verifique se a audiodescrição apresenta informações visuais relevantes que não são transmitidas pelo áudio original.",
        },
        {
            "codigo": "1.3.1",
            "nivel": "A",
            "nome": "Informações e relações",
            "descricao": "Informações, estrutura e relações transmitidas visualmente devem poder ser determinadas por software ou estar disponíveis em texto.",
            "importancia": "Ajuda tecnologias assistivas a interpretar títulos, listas, tabelas, formulários e outras estruturas.",
            "avaliacao": "Inspecione o HTML para verificar o uso adequado de elementos semânticos e relações programáticas.",
        },
        {
            "codigo": "1.3.2",
            "nivel": "A",
            "nome": "Sequência com significado",
            "descricao": "Quando a sequência de apresentação afeta o significado do conteúdo, a ordem de leitura deve ser correta.",
            "importancia": "Garante que pessoas que utilizam leitores de tela compreendam o conteúdo na sequência adequada.",
            "avaliacao": "Percorra o conteúdo na ordem do DOM e compare com a sequência visual e lógica da página.",
        },
        {
            "codigo": "1.3.3",
            "nivel": "A",
            "nome": "Características sensoriais",
            "descricao": "Instruções não devem depender exclusivamente de características sensoriais, como forma, cor, tamanho, localização visual ou som.",
            "importancia": "Evita que instruções sejam incompreensíveis para pessoas que não percebem determinada característica.",
            "avaliacao": "Procure instruções como 'clique no botão verde à direita' e verifique se há outra forma de identificar o elemento.",
        },
        {
            "codigo": "1.3.4",
            "nivel": "AA",
            "nome": "Orientação",
            "descricao": "O conteúdo não deve restringir sua visualização e operação a uma única orientação de tela, salvo quando uma orientação específica for essencial.",
            "importancia": "Permite que pessoas utilizem dispositivos na orientação mais adequada às suas necessidades.",
            "avaliacao": "Teste a página nas orientações retrato e paisagem.",
        },
        {
            "codigo": "1.3.5",
            "nivel": "AA",
            "nome": "Identificar a finalidade da entrada",
            "descricao": "A finalidade de campos que coletam informações sobre o usuário deve poder ser determinada por software quando aplicável.",
            "importancia": "Facilita o preenchimento de formulários, inclusive com recursos de preenchimento automático.",
            "avaliacao": "Verifique se campos pessoais utilizam identificadores de finalidade apropriados, como os valores de autocomplete.",
        },
        {
            "codigo": "1.4.1",
            "nivel": "A",
            "nome": "Utilização de cores",
            "descricao": "A cor não deve ser o único meio visual utilizado para transmitir informações, indicar ações ou distinguir elementos.",
            "importancia": "Ajuda pessoas com deficiência na percepção de cores a compreender informações e estados da interface.",
            "avaliacao": "Verifique se mensagens de erro, estados e instruções também utilizam texto, ícones ou outros indicadores.",
        },
        {
            "codigo": "1.4.3",
            "nivel": "AA",
            "nome": "Contraste mínimo",
            "descricao": "O texto deve apresentar contraste mínimo de 4,5:1, ou 3:1 para texto grande, conforme as condições do critério.",
            "importancia": "Facilita a leitura para pessoas com baixa visão e para usuários em diferentes condições de iluminação.",
            "avaliacao": "Meça o contraste entre texto e fundo e considere as exceções previstas no critério.",
        },
        {
            "codigo": "1.4.4",
            "nivel": "AA",
            "nome": "Redimensionar texto",
            "descricao": "O texto deve poder ser redimensionado em até 200%, sem perda de conteúdo ou funcionalidade.",
            "importancia": "Permite que pessoas com baixa visão ampliem o texto para facilitar a leitura.",
            "avaliacao": "Aumente o zoom do navegador até 200% e verifique se o conteúdo continua disponível e funcional.",
        },
        {
            "codigo": "1.4.10",
            "nivel": "AA",
            "nome": "Refluxo",
            "descricao": "O conteúdo deve poder ser apresentado sem rolagem em duas dimensões nas condições definidas pelo critério.",
            "importancia": "Facilita o uso em telas pequenas e com ampliação de conteúdo.",
            "avaliacao": "Teste a página em largura equivalente a 320 pixels CSS e verifique a necessidade de rolagem horizontal, considerando as exceções.",
        },
        {
            "codigo": "1.4.11",
            "nivel": "AA",
            "nome": "Contraste não textual",
            "descricao": "Componentes de interface e objetos gráficos necessários para compreender o conteúdo devem apresentar contraste adequado.",
            "importancia": "Ajuda pessoas com baixa visão a identificar controles, limites e informações gráficas.",
            "avaliacao": "Verifique o contraste de componentes e elementos gráficos essenciais em relação às cores adjacentes.",
        },
        {
            "codigo": "1.4.12",
            "nivel": "AA",
            "nome": "Espaçamento de texto",
            "descricao": "O conteúdo deve continuar disponível quando o usuário ajustar espaçamentos entre linhas, parágrafos, letras e palavras conforme o critério.",
            "importancia": "Permite personalizar a apresentação do texto para facilitar a leitura.",
            "avaliacao": "Aplique os valores de espaçamento definidos pelo critério e verifique se há perda ou sobreposição de conteúdo.",
        },
        {
            "codigo": "1.4.13",
            "nivel": "AA",
            "nome": "Conteúdo em foco ou sob o ponteiro",
            "descricao": "Conteúdo adicional exibido ao passar o ponteiro ou receber foco deve atender às condições de dispensação, acessibilidade e persistência.",
            "importancia": "Ajuda pessoas que ampliam a tela ou utilizam teclado a acessar conteúdos adicionais.",
            "avaliacao": "Teste menus, dicas e outros conteúdos que aparecem ao passar o ponteiro ou receber foco.",
        },
        {
            "codigo": "2.1.1",
            "nivel": "A",
            "nome": "Teclado",
            "descricao": "Toda funcionalidade deve poder ser operada por uma interface de teclado, sem exigir tempos específicos para cada pressionamento, salvo exceções.",
            "importancia": "Permite o uso por pessoas que não utilizam mouse ou dispositivos apontadores.",
            "avaliacao": "Navegue pela página usando Tab, Shift + Tab, Enter, Espaço e as teclas direcionais quando apropriado.",
        },
        {
            "codigo": "2.1.2",
            "nivel": "A",
            "nome": "Sem bloqueio de teclado",
            "descricao": "O foco do teclado não deve ficar preso em uma parte da página sem que o usuário consiga sair dela.",
            "importancia": "Evita que pessoas que navegam por teclado fiquem impedidas de continuar a navegação.",
            "avaliacao": "Teste a entrada e a saída de menus, diálogos, campos e componentes interativos usando teclado.",
        },
        {
            "codigo": "2.1.4",
            "nivel": "A",
            "nome": "Atalhos por caracteres",
            "descricao": "Atalhos que utilizam apenas letras, pontuação, números ou símbolos devem poder ser desativados, remapeados ou funcionar somente quando o componente correspondente estiver em foco.",
            "importancia": "Evita ativações acidentais, especialmente para pessoas que utilizam reconhecimento de voz.",
            "avaliacao": "Identifique atalhos de teclado de uma única tecla e verifique as opções previstas pelo critério.",
        },
        {
            "codigo": "2.2.1",
            "nivel": "A",
            "nome": "Ajustável por temporização",
            "descricao": "Limites de tempo definidos pelo conteúdo devem poder ser ajustados, desligados ou estendidos, salvo exceções.",
            "importancia": "Ajuda pessoas que precisam de mais tempo para ler, compreender ou interagir.",
            "avaliacao": "Verifique sessões, formulários e tarefas com tempo limite e as opções oferecidas ao usuário.",
        },
        {
            "codigo": "2.2.2",
            "nivel": "A",
            "nome": "Pausar, parar, ocultar",
            "descricao": "Conteúdos em movimento, piscando, rolando ou atualizados automaticamente devem oferecer mecanismos adequados de controle, conforme o critério.",
            "importancia": "Permite que pessoas com dificuldades de atenção, leitura ou processamento controlem conteúdos dinâmicos.",
            "avaliacao": "Verifique se animações, carrosséis e atualizações automáticas podem ser pausados, parados ou ocultados quando aplicável.",
        },
        {
            "codigo": "2.3.1",
            "nivel": "A",
            "nome": "Três flashes ou abaixo do limite",
            "descricao": "O conteúdo não deve piscar mais de três vezes por segundo, salvo quando estiver abaixo dos limites definidos.",
            "importancia": "Reduz o risco de crises em pessoas com epilepsia fotossensível.",
            "avaliacao": "Inspecione conteúdos com flashes e utilize ferramentas específicas quando necessário.",
        },
        {
            "codigo": "2.4.1",
            "nivel": "A",
            "nome": "Ignorar blocos",
            "descricao": "Deve existir um mecanismo para ignorar blocos de conteúdo repetidos em várias páginas.",
            "importancia": "Facilita a navegação por teclado e leitores de tela, permitindo chegar diretamente ao conteúdo principal.",
            "avaliacao": "Verifique a existência e o funcionamento de links para pular navegação ou mecanismos equivalentes.",
        },
        {
            "codigo": "2.4.2",
            "nivel": "A",
            "nome": "Página com título",
            "descricao": "As páginas devem possuir títulos que descrevam seu tópico ou finalidade.",
            "importancia": "Ajuda usuários a identificar a página, especialmente ao alternar entre abas e janelas.",
            "avaliacao": "Verifique se o documento possui um título descritivo no elemento title.",
        },
        {
            "codigo": "2.4.3",
            "nivel": "A",
            "nome": "Ordem do foco",
            "descricao": "Se uma página puder ser navegada sequencialmente e a sequência afetar o significado ou a operação, os componentes devem receber foco em uma ordem que preserve isso.",
            "importancia": "Mantém uma navegação previsível para pessoas que utilizam teclado.",
            "avaliacao": "Percorra os componentes com teclado e verifique se a ordem de foco é lógica.",
        },
        {
            "codigo": "2.4.4",
            "nivel": "A",
            "nome": "Finalidade do link (em contexto)",
            "descricao": "A finalidade de cada link deve poder ser determinada pelo texto do link ou pelo contexto programaticamente associado.",
            "importancia": "Ajuda pessoas que utilizam leitores de tela a compreender o destino ou a finalidade dos links.",
            "avaliacao": "Verifique se o texto ou contexto associado permite compreender a finalidade de cada link.",
        },
        {
            "codigo": "2.4.5",
            "nivel": "AA",
            "nome": "Várias formas",
            "descricao": "Deve existir mais de uma maneira de localizar uma página em um conjunto de páginas, salvo exceções.",
            "importancia": "Oferece alternativas para encontrar informações de acordo com as preferências do usuário.",
            "avaliacao": "Verifique a existência de mecanismos como busca, mapa do site ou navegação estruturada.",
        },
        {
            "codigo": "2.4.6",
            "nivel": "AA",
            "nome": "Cabeçalhos e rótulos",
            "descricao": "Cabeçalhos e rótulos devem descrever o tópico ou a finalidade do conteúdo ou componente.",
            "importancia": "Facilita a compreensão e a localização de informações.",
            "avaliacao": "Verifique se títulos e rótulos descrevem claramente as seções e os controles.",
        },
        {
            "codigo": "2.4.7",
            "nivel": "AA",
            "nome": "Foco visível",
            "descricao": "Qualquer interface operável por teclado deve possuir um indicador de foco visível.",
            "importancia": "Permite que usuários de teclado identifiquem qual elemento está selecionado.",
            "avaliacao": "Navegue pela página usando Tab e verifique se o foco está visualmente perceptível.",
        },
        {
            "codigo": "2.4.11",
            "nivel": "AA",
            "nome": "Foco não obscurecido (mínimo)",
            "descricao": "Quando um componente recebe foco, ele não pode ficar totalmente encoberto por conteúdo criado pelo autor.",
            "importancia": "Garante que usuários de teclado consigam identificar o elemento que está em foco.",
            "avaliacao": "Teste a navegação por teclado e observe se cabeçalhos fixos, banners ou outros elementos encobrem o foco.",
        },
        {
            "codigo": "2.5.1",
            "nivel": "A",
            "nome": "Gestos de ponteiro",
            "descricao": "Funcionalidades que utilizam gestos multiponto ou baseados em caminhos devem possuir alternativas por ponteiro simples, salvo exceções.",
            "importancia": "Ajuda pessoas que não conseguem realizar gestos complexos em telas sensíveis ao toque.",
            "avaliacao": "Verifique se gestos complexos possuem alternativas mais simples.",
        },
        {
            "codigo": "2.5.2",
            "nivel": "A",
            "nome": "Cancelamento de ponteiro",
            "descricao": "Ações acionadas por ponteiro devem atender às condições de cancelamento, reversão ou conclusão no evento de liberação.",
            "importancia": "Reduz ativações acidentais para pessoas com limitações motoras.",
            "avaliacao": "Teste ações com mouse e toque, observando se é possível cancelar ou desfazer ativações acidentais.",
        },
        {
            "codigo": "2.5.3",
            "nivel": "A",
            "nome": "Rótulo no nome",
            "descricao": "Para componentes com rótulo visível, o nome acessível deve conter o texto apresentado visualmente.",
            "importancia": "Melhora a compatibilidade com reconhecimento de voz e tecnologias assistivas.",
            "avaliacao": "Compare o texto visível dos controles com seus nomes acessíveis.",
        },
        {
            "codigo": "2.5.4",
            "nivel": "A",
            "nome": "Atuação por movimento",
            "descricao": "Funcionalidades acionadas por movimento do dispositivo ou do usuário devem possuir alternativas e permitir desativação, conforme o critério.",
            "importancia": "Oferece alternativas para pessoas que não conseguem realizar determinados movimentos.",
            "avaliacao": "Verifique funcionalidades acionadas por movimento e se existem controles alternativos.",
        },
        {
            "codigo": "2.5.7",
            "nivel": "AA",
            "nome": "Movimentos de arrastar",
            "descricao": "Funcionalidades que utilizam arrastar devem poder ser realizadas por um único ponteiro sem arrastar, salvo exceções.",
            "importancia": "Facilita o uso por pessoas com limitações de destreza ou que utilizam dispositivos apontadores alternativos.",
            "avaliacao": "Verifique se componentes que podem ser arrastados oferecem controles alternativos.",
        },
        {
            "codigo": "2.5.8",
            "nivel": "AA",
            "nome": "Tamanho do alvo (mínimo)",
            "descricao": "Alvos de interação devem ter pelo menos 24 por 24 pixels CSS ou atender às condições de espaçamento ou às demais exceções previstas.",
            "importancia": "Facilita a ativação de controles por pessoas com limitações motoras.",
            "avaliacao": "Meça os alvos interativos e verifique as exceções e condições de espaçamento do critério.",
        },
        {
            "codigo": "3.1.1",
            "nivel": "A",
            "nome": "Idioma da página",
            "descricao": "O idioma padrão de cada página deve poder ser determinado por software.",
            "importancia": "Ajuda leitores de tela a pronunciar corretamente o conteúdo.",
            "avaliacao": "Verifique se o elemento html possui um atributo lang válido e adequado ao idioma principal.",
        },
        {
            "codigo": "3.1.2",
            "nivel": "AA",
            "nome": "Idioma das partes",
            "descricao": "O idioma de trechos ou frases em outro idioma deve poder ser determinado por software, exceto nomes próprios, termos técnicos e outras exceções.",
            "importancia": "Permite que tecnologias assistivas alterem a pronúncia conforme o idioma do trecho.",
            "avaliacao": "Verifique se mudanças de idioma no conteúdo estão identificadas programaticamente.",
        },
        {
            "codigo": "3.2.1",
            "nivel": "A",
            "nome": "Em foco",
            "descricao": "Receber foco não deve provocar uma mudança inesperada de contexto.",
            "importancia": "Torna a navegação previsível para pessoas que utilizam teclado ou tecnologias assistivas.",
            "avaliacao": "Percorra os controles com teclado e verifique se o foco não provoca mudanças inesperadas de página ou contexto.",
        },
        {
            "codigo": "3.2.2",
            "nivel": "A",
            "nome": "Em entrada",
            "descricao": "Alterar a configuração de um componente não deve provocar automaticamente uma mudança de contexto, salvo quando o usuário tiver sido informado.",
            "importancia": "Evita mudanças inesperadas durante o preenchimento de formulários.",
            "avaliacao": "Altere valores de campos e seleções e verifique se a página muda de contexto inesperadamente.",
        },
        {
            "codigo": "3.2.3",
            "nivel": "AA",
            "nome": "Navegação consistente",
            "descricao": "Mecanismos de navegação repetidos em um conjunto de páginas devem aparecer na mesma ordem relativa.",
            "importancia": "Ajuda usuários a localizar recursos de navegação de forma previsível.",
            "avaliacao": "Compare a organização da navegação entre diferentes páginas do sistema.",
        },
        {
            "codigo": "3.2.4",
            "nivel": "AA",
            "nome": "Identificação consistente",
            "descricao": "Componentes que possuem a mesma funcionalidade em um conjunto de páginas devem ser identificados consistentemente.",
            "importancia": "Facilita o reconhecimento de controles e funcionalidades.",
            "avaliacao": "Compare rótulos e identificações de componentes equivalentes entre páginas.",
        },
        {
            "codigo": "3.2.6",
            "nivel": "A",
            "nome": "Ajuda consistente",
            "descricao": "Mecanismos de ajuda repetidos em várias páginas devem aparecer na mesma ordem relativa, conforme as condições do critério.",
            "importancia": "Ajuda usuários a encontrar suporte de maneira previsível.",
            "avaliacao": "Compare a posição relativa dos mecanismos de ajuda nas páginas do sistema.",
        },
        {
            "codigo": "3.3.1",
            "nivel": "A",
            "nome": "Identificação de erros",
            "descricao": "Se um erro de entrada for detectado automaticamente, o item com erro deve ser identificado e o erro descrito em texto.",
            "importancia": "Permite que usuários compreendam onde ocorreu um erro e como identificá-lo.",
            "avaliacao": "Envie formulários com dados inválidos e verifique se os erros são identificados em texto.",
        },
        {
            "codigo": "3.3.2",
            "nivel": "A",
            "nome": "Rótulos ou instruções",
            "descricao": "Devem ser fornecidos rótulos ou instruções quando o conteúdo exigir entrada de dados pelo usuário.",
            "importancia": "Ajuda pessoas a compreender o que deve ser preenchido em cada campo.",
            "avaliacao": "Verifique se campos e controles possuem rótulos ou instruções claros e associados.",
        },
        {
            "codigo": "3.3.3",
            "nivel": "AA",
            "nome": "Sugestão de erro",
            "descricao": "Quando um erro de entrada for identificado e houver sugestões conhecidas para corrigi-lo, elas devem ser fornecidas, salvo exceções.",
            "importancia": "Ajuda usuários a corrigir erros sem precisar descobrir sozinhos o formato esperado.",
            "avaliacao": "Provoque erros de preenchimento e verifique se são apresentadas sugestões úteis.",
        },
        {
            "codigo": "3.3.4",
            "nivel": "AA",
            "nome": "Prevenção de erros (legal, financeiro, dados)",
            "descricao": "Envios que envolvam compromissos legais, transações financeiras ou alteração/exclusão de dados devem possuir mecanismos de revisão, confirmação ou reversão, conforme o critério.",
            "importancia": "Reduz consequências de erros em operações importantes.",
            "avaliacao": "Verifique se operações abrangidas pelo critério podem ser revisadas, confirmadas ou revertidas.",
        },
        {
            "codigo": "3.3.7",
            "nivel": "A",
            "nome": "Entrada redundante",
            "descricao": "Informações já fornecidas pelo usuário no mesmo processo devem ser preenchidas automaticamente ou disponibilizadas para seleção, salvo exceções.",
            "importancia": "Reduz esforço repetitivo e a possibilidade de erros de digitação.",
            "avaliacao": "Verifique se dados já informados precisam ser digitados novamente durante o mesmo processo.",
        },
        {
            "codigo": "3.3.8",
            "nivel": "AA",
            "nome": "Autenticação acessível (mínimo)",
            "descricao": "Processos de autenticação não devem exigir testes de função cognitiva, salvo exceções previstas no critério.",
            "importancia": "Facilita o acesso de pessoas com limitações cognitivas e de memória.",
            "avaliacao": "Verifique se autenticação oferece alternativas acessíveis, como suporte a gerenciadores de senhas e mecanismos de copiar e colar.",
        },
        {
            "codigo": "4.1.2",
            "nivel": "A",
            "nome": "Nome, função e valor",
            "descricao": "Para componentes de interface, nome e função devem poder ser determinados por software; estados, propriedades e valores também devem poder ser definidos programaticamente.",
            "importancia": "Permite que tecnologias assistivas identifiquem e comuniquem corretamente os controles.",
            "avaliacao": "Inspecione componentes personalizados e verifique seus nomes, funções, estados e valores na árvore de acessibilidade.",
        },
        {
            "codigo": "4.1.3",
            "nivel": "AA",
            "nome": "Mensagens de status",
            "descricao": "Mensagens de status devem poder ser apresentadas por tecnologias assistivas sem exigir que recebam foco.",
            "importancia": "Permite que usuários de leitores de tela percebam atualizações e resultados de ações.",
            "avaliacao": "Verifique mensagens dinâmicas, como confirmações, erros e resultados, e se são anunciadas adequadamente.",
        },
    ]

    return render(
        request,
        "sobre_acessibilidade.html",
        {"criterios": criterios}
    )

