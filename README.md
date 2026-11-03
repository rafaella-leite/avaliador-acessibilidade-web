# Avaliador de Acessibilidade Web

## Sobre o projeto

O **Avaliador de Acessibilidade Web** é um projeto de Trabalho de Conclusão de Curso (TCC) do curso de Sistemas de Informação da Universidade Federal de Lavras (UFLA).

A proposta consiste no desenvolvimento de uma plataforma web para auxiliar na identificação de possíveis barreiras de acessibilidade em páginas da web, utilizando como referência as diretrizes das Web Content Accessibility Guidelines (WCAG).

A plataforma tem como objetivo apresentar informações sobre os problemas identificados, os elementos relacionados a essas ocorrências e orientações que possam auxiliar na melhoria da acessibilidade das páginas analisadas.

O projeto está em desenvolvimento.

## Objetivo

Desenvolver uma plataforma web que permita analisar páginas por meio de seus endereços URL, identificar possíveis problemas de acessibilidade e apresentar resultados organizados e orientações relacionadas às diretrizes WCAG.

## Tecnologias utilizadas

As principais tecnologias utilizadas no desenvolvimento são:

- **Python:** linguagem de programação principal.
- **Django:** framework web utilizado no desenvolvimento do sistema.
- **HTML5:** estruturação das páginas.
- **CSS3:** estilização e apresentação da interface.
- **Beautiful Soup:** processamento e análise do HTML.
- **Requests:** realização de requisições HTTP para obtenção do conteúdo das páginas.

## Funcionalidades

### Em desenvolvimento

- Recebimento de endereços URL para análise.
- Validação dos endereços informados.
- Obtenção e processamento do conteúdo HTML das páginas.
- Identificação de possíveis problemas de acessibilidade por verificações automatizadas.
- Apresentação dos resultados encontrados.
- Associação dos problemas identificados aos critérios WCAG correspondentes.
- Apresentação de orientações para auxiliar na correção dos problemas.

As funcionalidades serão implementadas e avaliadas progressivamente durante o desenvolvimento do projeto.

## Acessibilidade e WCAG

O projeto utiliza como referência as diretrizes WCAG 2.2 (Web Content Accessibility Guidelines), que estabelecem recomendações para tornar conteúdos e aplicações web mais acessíveis.

As diretrizes são organizadas em quatro princípios:

- **Perceptível:** as informações devem ser apresentadas de formas que possam ser percebidas pelos usuários.
- **Operável:** os componentes e a navegação devem permitir interação.
- **Compreensível:** as informações e o funcionamento da interface devem ser compreensíveis.
- **Robusto:** o conteúdo deve ser compatível com diferentes agentes de usuário e tecnologias assistivas.

**Importante:** avaliações automatizadas conseguem identificar apenas parte dos problemas de acessibilidade. Portanto, a ausência de problemas identificados não significa que uma página seja totalmente acessível ou esteja em conformidade com todas as diretrizes WCAG.

## Como executar o projeto

### 1. Pré-requisitos

Para executar o projeto localmente, é necessário ter instalado:

- Python;
- Git;
- pip.

### 2. Clonar o repositório

```bash
git clone URL_DO_REPOSITORIO
```

### 3. Acessar a pasta do projeto

```bash
cd avaliador-acessibilidade-web
```

### 4. Criar um ambiente virtual

```bash
python -m venv .venv
```

### 5. Ativar o ambiente virtual

No Windows (PowerShell):

```powershell
.\.venv\Scripts\Activate.ps1
```

### 6. Instalar as dependências

As dependências devem ser instaladas conforme o arquivo `requirements.txt`, quando disponibilizado.

```bash
pip install -r requirements.txt
```

### 7. Executar as migrações

```bash
python manage.py migrate
```

### 8. Iniciar o servidor

```bash
python manage.py runserver
```

### 9. Acessar a aplicação

Abra o navegador e acesse:

http://127.0.0.1:8000/

## Estrutura do projeto

A organização atual do projeto segue uma estrutura Django:

```text
TCC/
│
├── config/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── myapp/
│   ├── migrations/
│   ├── services/
│   │   └── accessibility.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
│
├── static/
│   └── style.css
│
├── templates/
│   ├── index.html
│   └── resultados.html
│
├── manage.py
└── README.md
```

## Limitações

A análise automatizada não substitui uma avaliação completa de acessibilidade.

Algumas barreiras dependem de interpretação contextual, avaliação manual, testes de navegação e utilização de tecnologias assistivas.

Além disso, páginas que utilizam JavaScript para gerar conteúdo dinamicamente podem apresentar limitações na análise baseada exclusivamente no HTML obtido por requisições HTTP.

Essas limitações serão consideradas durante o desenvolvimento e a avaliação da plataforma.

## Contexto acadêmico

Este projeto está sendo desenvolvido como Trabalho de Conclusão de Curso (TCC) em Sistemas de Informação na Universidade Federal de Lavras (UFLA).

---

**Status:** Em desenvolvimento.

**Instituição:** Universidade Federal de Lavras (UFLA).

**Curso:** Sistemas de Informação.
