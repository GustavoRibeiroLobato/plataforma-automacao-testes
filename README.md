# Plataforma de Automação de Testes Web

Plataforma desenvolvida em Python para automação e análise de testes funcionais de login em aplicações web.

O projeto utiliza Playwright para identificar automaticamente campos de autenticação, preencher formulários, executar tentativas de login e analisar as alterações ocorridas na aplicação.

## Objetivo

O objetivo do projeto é desenvolver uma estratégia de automação capaz de testar formulários de login sem depender exclusivamente de seletores específicos de uma aplicação.

A ferramenta utiliza diferentes estratégias para identificar:

- Campo de usuário;
- Campo de senha;
- Botão de login.

Após a identificação dos elementos, o sistema realiza uma tentativa de autenticação e coleta evidências para determinar o resultado provável do teste.

## Tecnologias

- Python
- Playwright
- Pytest
- HTML
- CSS
- Git
- GitHub

## Funcionalidades

### 1. Detecção automática de elementos

A ferramenta utiliza diferentes estratégias para localizar os elementos do formulário:

- `get_by_label()`;
- `get_by_placeholder()`;
- Seletores por `id`;
- Seletores por `name`;
- Seletores por tipo de input;
- Análise estrutural do formulário;
- Análise de atributos de botões.

### 2. Estabilização da página

Após a tentativa de login, a aplicação aguarda a estabilização da página antes de realizar a avaliação.

São analisados:

- Quantidade de elementos;
- Altura da página;
- Tamanho do conteúdo textual.

### 3. Avaliação baseada em evidências

O resultado do login é determinado por um sistema de pontuação.

Entre os critérios analisados estão:

- Indicadores de sucesso;
- Indicadores de erro;
- Permanência do formulário;
- Alteração na quantidade de elementos;
- Alteração do conteúdo textual;
- Alteração da altura da página;
- Alteração da URL.

### 4. Geração de relatório

Ao final do teste, a ferramenta gera um relatório HTML contendo:

- Data e hora do teste;
- URL inicial;
- URL final;
- Usuário utilizado;
- Método de detecção;
- Tempo de detecção;
- Critérios de avaliação;
- Pontuação;
- Classificação;
- Evidências encontradas.

## Classificação dos resultados

A ferramenta utiliza a pontuação obtida na avaliação para classificar o resultado:

| Pontuação | Classificação |
|---|---|
| Maior ou igual a 5 | SUCESSO PROVÁVEL |
| Menor ou igual a -5 | FALHA PROVÁVEL |
| Entre -5 e 5 | INCONCLUSIVO |

As classificações representam uma estimativa baseada nas evidências coletadas, não uma garantia absoluta do resultado da autenticação.

## Evidências visuais

### Sucesso provável

**Formulário de login e login concluído**

<div align="center">
  <img src="campos_login_detectados.png" width="45%">
  <img src="login_concluido.png" width="45%">
</div>

### Falha provável

**Formulário de login e tentativa de autenticação com falha**

<div align="center">
  <img src="campos_login_detectados_falha.png" width="45%">
  <img src="falha_login.png" width="45%">
</div>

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
├── evidencias/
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
git clone https://github.com/GustavoRibeiroLobato/plataforma-automacao-testes
cd Plataforma de teste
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

```text
Link: URL_DO_SITE
Usuario: USUARIO
Senha: SENHA
```

## Testes automatizados

O projeto utiliza Pytest para verificar o funcionamento dos módulos e das funcionalidades internas da plataforma.

Para executar a suíte de testes, utilize:

```bash
pytest -v
```

**Resultado atual:** 54 testes automatizados aprovados.

Os testes verificam componentes como:

- Detecção de campos;
- Avaliação dos resultados;
- Estabilização da página;
- Fluxo de execução;
- Geração de relatórios.

## Autor

**Desenvolvido por Gustavo Ribeiro Lobato**

- [GitHub](https://github.com/GustavoRibeiroLobato)
- [LinkedIn](https://www.linkedin.com/in/gustavo-ribeiro-lobato/)

## Licença

Este projeto está sob a licença MIT. Consulte o arquivo `LICENSE` para mais informações.