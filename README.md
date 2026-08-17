# Plataforma de Automação de Testes Web

Plataforma desenvolvida em Python para automação e análise de testes de login em aplicações web.

O projeto utiliza Playwright para identificar automaticamente campos de autenticação, preencher formulários, executar tentativas de login e analisar as alterações ocorridas na aplicação.

## Objetivo

O objetivo do projeto é desenvolver uma estratégia de automação capaz de testar formulários de login sem depender exclusivamente de seletores específicos de uma aplicação.

A ferramenta utiliza diferentes estratégias para identificar:

- Campo de usuário;
- Campo de senha;
- Botão de login.

Após a identificação dos elementos, o sistema realiza a tentativa de autenticação e coleta evidências para determinar o resultado provável do teste.

## Tecnologias

- Python
- Playwright
- HTML
- CSS
- Git
- GitHub

## Funcionalidades

### Detecção automática de elementos

A ferramenta utiliza diferentes estratégias para localizar os elementos do formulário:

- `get_by_label()`
- `get_by_placeholder()`
- Seletores por `id`
- Seletores por `name`
- Seletores por tipo de input
- Análise estrutural do formulário
- Análise de atributos de botões

### Estabilização da página

Após a tentativa de login, a aplicação aguarda a estabilização da página antes de realizar a avaliação.

São analisados:

- Quantidade de elementos;
- Altura da página;
- Tamanho do conteúdo textual.

### Avaliação baseada em evidências

O resultado do login é determinado por um sistema de pontuação.

Entre os critérios analisados estão:

- Indicadores de sucesso;
- Indicadores de erro;
- Permanência do formulário;
- Alteração na quantidade de elementos;
- Alteração do conteúdo textual;
- Alteração da altura da página;
- Alteração da URL.

## Classificação

- pontos ≥ 5    ->    SUCESSO PROVÁVEL
- pontos ≤ -5    ->    FALHA PROVÁVEL
- do contrário  resutado é inconclusivo 

## Screenshot Sucesso Provavel
<div align="center">
  <p><strong>Formulario Login</strong> vs <strong>Login Concluido</strong></p>
  <img src="evidencias/campos_login_detectados.png" width="45%">
  <img src="evidencias/login_concluido.png" width="45%">
</div>

## Screenshot Falha Provavel
<div align="center">
  <p><strong>Formulario Login</strong> vs <strong>Falha Login</strong></p>
  <img src="evidencias/campos_login_detectados_falha.png" width="45%">
  <img src="evidencias/falha_login.png" width="45%">
</div>

### Geração de relatório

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
├── requirements.txt
├── README.md
└── .gitignore

## ▶️ Como executar o projeto

### 1. Clone o repositório

```
git clone https://github.com/seu-usuario/plataforma-automacao-testes.git
cd organizador-de-arquivos
```

---

### 2. Crie um ambiente virtual

```
python -m venv .venv
```

---

### 3. Ative o ambiente virtual

**Windows:**

```
.venv\Scripts\activate
```


### 4. Instale as dependências

```
pip install -r requirements.txt
```

---

### 5. Instale os navegadores do Playwright

```
playwright install
```

---

### 6. Execute o projeto

```
python usuario.py
```

---

### 7. Informe

```
Link: URL_DO_SITE
Usuario: USUARIO
Senha: SENHA
```

---
# Autor

### Desenvolvido por Gustavo Ribeiro Lobato
- [Acesse o meu GitHub](https://github.com/GustavoRibeiroLobato).
- [Me adicione no LinkedIn](www.linkedin.com/in/gustavo-ribeiro-lobato).

# Licença
### Este projeto está sob a licença MIT.
