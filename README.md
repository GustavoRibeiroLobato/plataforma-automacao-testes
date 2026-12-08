# Plataforma de Automação de Testes Web

Plataforma desenvolvida em Python para automatizar a execução e a análise de testes funcionais de login em aplicações web.

O projeto utiliza **Playwright** para interagir com páginas web, identificar automaticamente os elementos de autenticação, preencher formulários e executar tentativas de login. Após a execução, a plataforma coleta evidências da aplicação e utiliza critérios de avaliação para classificar o resultado provável do teste.

## Objetivo

Desenvolver uma solução de automação capaz de executar testes funcionais de login em diferentes aplicações web, reduzindo a dependência de seletores específicos de cada página.

A plataforma utiliza estratégias complementares para identificar:

- Campo de usuário ou e-mail;
- Campo de senha;
- Botão de autenticação.

Após identificar os elementos, o sistema realiza a tentativa de login, acompanha as alterações da página e analisa as evidências coletadas.

## Tecnologias utilizadas

- **Python:** linguagem principal do projeto;
- **Playwright:** automação e interação com aplicações web;
- **Pytest:** testes automatizados dos módulos internos;
- **HTML e CSS:** estrutura e apresentação dos relatórios;
- **Git e GitHub:** versionamento e hospedagem do código.

## Funcionalidades

### 1. Detecção automática de elementos

A plataforma utiliza duas estratégias complementares para identificar os elementos do formulário de autenticação.

**Locators conhecidos:**

- `get_by_label()`;
- `get_by_placeholder()`;
- Seletores por `id`;
- Seletores por `name`;
- Seletores por tipo de input;
- Identificação de botões por função e atributos.

**Análise estrutural:**

Quando algum elemento não é identificado pela primeira estratégia, o sistema realiza uma análise estrutural do formulário para tentar localizar os elementos restantes.

A combinação dessas estratégias permite realizar uma detecção híbrida, aproveitando os elementos encontrados por cada abordagem.

### 2. Estabilização da página

Após a tentativa de autenticação, a plataforma acompanha as alterações da página para identificar quando o estado da aplicação se estabiliza.

São consideradas métricas como:

- Quantidade de elementos;
- Altura da página;
- Tamanho do conteúdo textual.

A ferramenta também monitora indicadores de sucesso e erro durante a execução.

### 3. Avaliação baseada em evidências

O resultado da tentativa de login é avaliado por um sistema de pontuação.

Entre os critérios considerados estão:

- Presença de mensagens indicativas de sucesso;
- Presença de mensagens indicativas de erro;
- Permanência ou desaparecimento do formulário;
- Alterações na quantidade de elementos;
- Alterações no conteúdo textual;
- Alterações na altura da página;
- Mudanças no endereço da aplicação.

As evidências são combinadas para produzir uma classificação do resultado.

### 4. Destaque visual dos elementos

Durante a execução, a plataforma aplica destaques visuais aos campos identificados e aos indicadores de resultado.

São utilizadas cores para facilitar a identificação dos campos de usuário, senha e botão de autenticação, além de mensagens indicativas de sucesso ou erro.

### 5. Geração de relatórios

Ao final da execução, a ferramenta gera um relatório em HTML com informações sobre o teste realizado.

Entre os dados apresentados estão:

- Data e hora da execução;
- URL inicial e URL final;
- Usuário utilizado;
- Origem dos elementos identificados;
- Estratégia de detecção utilizada;
- Métricas de tempo;
- Critérios de avaliação;
- Pontuação obtida;
- Classificação do resultado;
- Evidências coletadas.

## Classificação dos resultados

A plataforma utiliza os pontos obtidos durante a avaliação para classificar o resultado da tentativa de autenticação.

| Pontuação | Classificação |
|---|---|
| Maior ou igual a 5 | SUCESSO PROVÁVEL |
| Menor ou igual a -5 | FALHA PROVÁVEL |
| Entre -5 e 5 | INCONCLUSIVO |

**Importante:** as classificações representam uma estimativa baseada nas evidências observadas durante a execução. Não constituem uma confirmação absoluta de que a autenticação foi concluída ou rejeitada.

## Evidências visuais

As imagens abaixo apresentam exemplos das etapas e dos resultados produzidos pela plataforma.

### Detecção dos campos de autenticação

![Campos de login detectados](campos_login_detectados.png)

### Sucesso provável

![Sucesso provável](sucesso_provavel.png)

### Falha provável

![Falha provável](falha_provavel.png)

### Resultado inconclusivo

![Resultado inconclusivo](inconclusivo.png)

## Estrutura do projeto

```text
.
├── usuario.py
├── teste_login.py
├── detector_campos.py
├── estabilizador_pagina.py
├── avaliador_login.py
├── palavras_chave.py
├── relatorio.py
├── diario de desenvolvimento/
├── tests/
│   ├── conftest.py
│   ├── test_avaliador_login.py
│   ├── test_detector_campos.py
│   ├── test_estabilizador_pagina.py
│   ├── test_fluxo_login.py
│   └── test_relatorio.py
├── requirements.txt
├── README.md
├── .gitignore
└── LICENSE
```

## Como executar o projeto

### 1. Clone o repositório

```bash
git clone https://github.com/GustavoRibeiroLobato/plataforma-automacao-testes.git
cd plataforma-automacao-testes
```

### 2. Crie um ambiente virtual

```bash
python -m venv .venv
```

### 3. Ative o ambiente virtual

**Windows:**

```bash
.venv\Scripts\activate
```

### 4. Instale as dependências

```bash
pip install -r requirements.txt
```

### 5. Instale os navegadores do Playwright

```bash
playwright install
```

### 6. Execute a plataforma

```bash
python usuario.py
```

### 7. Informe os dados para o teste

A plataforma solicitará as informações necessárias no terminal:

```text
Link: URL_DO_SITE
Usuario: USUARIO
Senha: SENHA
```

Informe o endereço da aplicação e as credenciais de uma conta de teste autorizada.

## Testes automatizados

O projeto utiliza **Pytest** para verificar o funcionamento dos módulos e das funcionalidades internas da plataforma.

Para executar todos os testes, utilize:

```bash
python -m pytest -v
```

**Resultado atual: 81 testes automatizados aprovados.**

A suíte de testes verifica:

- Detecção de campos e botões;
- Combinação das estratégias de identificação;
- Avaliação e classificação dos resultados;
- Identificação de mensagens de sucesso e erro;
- Estabilização da página;
- Coleta de evidências;
- Fluxo de execução;
- Geração de relatórios HTML.

## Autor

**Desenvolvido por Gustavo Ribeiro Lobato**

- [GitHub](https://github.com/GustavoRibeiroLobato)
- [LinkedIn](https://www.linkedin.com/in/gustavo-ribeiro-lobato/)

