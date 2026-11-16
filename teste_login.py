from playwright.sync_api import sync_playwright
from detector_campos import analisador_formulario_autenticacao
from estabilizador_pagina import coletar_estado, esperar_pagina_estavel
from avaliador_login import avaliar_login, classificar_login
from relatorio import gerar_relatorio
from time import perf_counter, sleep


def destacar(locator, cor, texto):
    """
    Destaca visualmente um elemento identificado durante o teste.

    O destaque facilita a inspeção visual dos campos encontrados
    pelo mecanismo de detecção automática.
    """

    locator.wait_for(state="visible")
    locator.evaluate(f"""
        (el) => {{
            el.style.outline = "4px solid {cor}";
            el.style.outlineOffset = "2px";
            el.title = "{texto}";
        }}
    """)
    return locator



def preencher_formulario(resultado, usuario, senha, botao, link, tempo_deteccao, metodo ):

    """
    Preenche o formulário de login, executa a tentativa de acesso
    e encaminha os dados para avaliação do resultado.
    """

    # Destaca e preenche o campo de usuário.
    
    cor_usuario = destacar(resultado["usuario"]["locator"], "red", "Campo Usuario")
    cor_usuario.press_sequentially(usuario, delay=200)

    # Destaca e preenche o campo de senha.
    cor_senha = destacar(resultado["senha"]["locator"], "yellow", "Campo Senha")
    cor_senha.press_sequentially(senha, delay=200)

    # Destaca o botão identificado pelo detector.
    cor_botao = destacar(botao, "green", "Campo Botao")

    link.wait_for_load_state("networkidle")

    # Registra uma evidência visual dos elementos identificados.
    link.screenshot(path = 'campos_login_detectados.png', full_page = True)

    # Registra o estado da aplicação antes da tentativa de login.
    url_inicial = link.url

    estado_antes = coletar_estado(link)
    print(f"estado antes: {estado_antes}")

    # Executa a tentativa de login.
    cor_botao.click()

   # Aguarda o término das alterações provocadas pelo login.
    estabilizou = esperar_pagina_estavel(link)
    if not estabilizou:
        print("Página não estabilizou no tempo limite")
        link.screenshot(path="falha_login.png", full_page=True)

        return

    
    # Registra o estado da aplicação após a tentativa de login.
    estado_depois = coletar_estado(link)
    url_final = link.url
    print(f"Estado Depois: {estado_depois}")


    # Analisa as evidências coletadas e calcula a pontuação.
    pontos, evidencias, fatores = avaliar_login(
                link,
                estado_antes,
                estado_depois,
                cor_usuario,
                cor_senha,
                cor_botao,
                tempo_deteccao,
                metodo,
                url_inicial,
                url_final
            )
    classificacao = classificar_login(pontos)

    print(f"Pontuação: {pontos}")
    print(f"Resultado: {classificacao}")

    for evidencia in evidencias:
            print("--", evidencia)

    # Registra uma evidência visual correspondente ao resultado.
    if classificacao == "SUCESSO PROVÁVEL":
        link.screenshot(path="login_concluido.png", full_page=True)
            
    else:
        link.screenshot(path="falha_login.png", full_page=True)


    # Organiza os dados utilizados na geração do relatório.
    relatorio = {
        "url_inicial": url_inicial,
        "url_final": url_final,
        "usuario": usuario,
        "tempo_deteccao": tempo_deteccao,
        "metodo_deteccao": metodo,
        "deteccao_campos": {
            "Usuário": resultado["usuario"]["origem"],
            "Senha": resultado["senha"]["origem"],
            "Botão de login": resultado["botao"]["origem"]
        },

        "estado_antes": estado_antes,
        "estado_depois": estado_depois,

        "pontuacao": pontos,
        "resultado": classificacao,

        "evidencias": evidencias,
        "fatores": fatores,

        
        #"deteccao_campos": {
         #   "Usuário": (
          #      resultado["usuario"]["origem"]
           #     if resultado["usuario"] is not None
            #    else "Não encontrado"
            #),

            #"Senha": (
             #   resultado["senha"]["origem"]
              #  if resultado["senha"] is not None
               # else "Não encontrado"
            #),

            #"Botão de login": (
             #   resultado["botao"]["origem"]
              #  if resultado["botao"] is not None
               # else "Não encontrado"
            #)
             #   },

    }
    gerar_relatorio(relatorio)


def campo_encontrados(link, usuario, senha):
    """
    Executa a detecção automática dos campos de autenticação
    e inicia o preenchimento do formulário.
    """
    inicio = perf_counter()
    print(link.locator("input").count())
    resultado = analisador_formulario_autenticacao(link)
    
    fim = perf_counter()
    tempo_deteccao = fim - inicio
    print(f"Tempo de detecção: {tempo_deteccao:.3f}s")


    # Garante que os três elementos necessários foram encontrados.
    assert resultado["usuario"] is not None, "Campo usuário não encontrado"
    assert resultado["senha"] is not None, "Campo senha não encontrado"
    assert resultado["botao"] is not None, "Botão não encontrado"


    origem_usuario = resultado["usuario"]["origem"]

    origem_senha = resultado["senha"]["origem"]

    campo_botao = resultado["botao"]["locator"]
    origem_botao = resultado["botao"]["origem"]
    metodo = resultado["metodo"]


    print(f"Campo email encontrado via: [{origem_usuario}]")
    
    
    
    print(f"Campo senha encontrado via [{origem_senha}]")
    

    link.wait_for_timeout(500)

   
    print(f"Botão encontrado via [{origem_botao}]")

    print(f"Método utilizado: {metodo}")

    print("USUÁRIO")
    print(resultado["usuario"]["locator"].get_attribute("id"))
    print(resultado["usuario"]["locator"].get_attribute("name"))
    print(resultado["usuario"]["locator"].get_attribute("placeholder"))

    print()

    print("SENHA")
    print(resultado["senha"]["locator"].get_attribute("id"))
    print(resultado["senha"]["locator"].get_attribute("name"))
    print(resultado["senha"]["locator"].get_attribute("placeholder"))

    preencher_formulario(resultado, usuario, senha, campo_botao, link, tempo_deteccao, metodo )

    sleep(5)



def login(link, usuario, senha):
    """
    Controla a execução do teste de login e trata possíveis erros.
    """
    try:
        campo_encontrados(link, usuario, senha)
    except AssertionError as error:
        print(f"\n{error}")
    except Exception as error:
        print(f"\n{error}")
