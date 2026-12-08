from detector_campos import analisador_formulario_autenticacao
from estabilizador_pagina import coletar_estado, esperar_pagina_estavel, aguardar_resultado_login
from avaliador_login import avaliar_login, classificar_login
from relatorio import gerar_relatorio
from time import perf_counter, sleep


def aguardar_formulario_disponivel(page, timeout=30):
    """
    Aguarda até que usuário, senha e botão de login
    sejam identificados e estejam visíveis.
    """

    inicio = perf_counter()

    while perf_counter() - inicio < timeout:

        try:
            resultado = analisador_formulario_autenticacao(page)

            campos_encontrados = all(
                resultado[campo] is not None
                for campo in ("usuario", "senha", "botao")
            )

            if campos_encontrados:
                return True

        except Exception:
            pass

        sleep(0.2)

    return False


def destacar(locator, cor, texto):
    """
    Destaca visualmente um elemento identificado durante o teste.

    O destaque facilita a inspeção visual dos campos encontrados
    pelo mecanismo de detecção automática.
    """

    locator.wait_for(state="visible")
    locator.evaluate("""
        (el, dados) => {
            el.style.outline = `4px solid ${dados.cor}`;
            el.style.outlineOffset = "2px";
            el.title = dados.texto;
        }""",
        {"cor": cor, "texto": texto}
    )
    return locator

def destacar_mensagem_sucesso(locator, texto):
    try:
        locator.wait_for(state="visible")

        locator.evaluate("""
            (el, texto) => {
                el.style.outline = "3px solid #16a34a";
                el.style.outlineOffset = "3px";
                el.style.backgroundColor = "#dcfce7";
                el.style.borderRadius = "4px";
                el.style.padding = "4px";
                el.title = "Indicador de sucesso identificado: " + texto;
            }
        """, texto)

        return True

    except Exception as erro:
        print(f"Não foi possível destacar o indicador de sucesso: {erro}")
        return False
    

def destacar_mensagem_erro(locator, texto):
    """
    Destaca uma mensagem de erro nova ou alterada
    após a tentativa de login.
    """

    try:
        locator.wait_for(state="visible")

        locator.evaluate("""
            (el, texto) => {
                el.style.outline = "3px solid #dc2626";
                el.style.outlineOffset = "3px";
                el.style.backgroundColor = "#fee2e2";
                el.style.borderRadius = "4px";
                el.style.padding = "4px";
                el.title = "Erro identificado após a tentativa de login: " + texto;
            }
        """, texto)

        return True

    except Exception as erro:
        print(f"Não foi possível destacar a mensagem: {erro}")
        return False


def aguardar_destaques_renderizados(page):
    """
    Aguarda dois ciclos de renderização do navegador
    e verifica se os três elementos receberam seus destaques.
    """

    page.evaluate("""
        () => new Promise(resolve => {
            requestAnimationFrame(() => {
                requestAnimationFrame(resolve);
            });
        })
    """)

    return page.evaluate("""
        () => {
            const elementos = [...document.querySelectorAll(
                '[title="Campo Usuario"], ' +
                '[title="Campo Senha"], ' +
                '[title="Campo Botao"]'
            )];

            return elementos.length === 3 &&
                elementos.every(el =>
                    getComputedStyle(el).outlineStyle !== "none"
                );
        }
    """)



def preencher_formulario(resultado, usuario, senha, botao, link, tempos, inicio_total, metodo ):

    """
    Preenche o formulário de login, executa a tentativa de acesso
    e encaminha os dados para avaliação do resultado.
    """

    cor_usuario = resultado["usuario"]["locator"]
    cor_senha = resultado["senha"]["locator"]


    # Destaca os três elementos.

    inicio_destaque = perf_counter()

    cor_usuario = destacar(
        cor_usuario, "red", "Campo Usuario"
    )

    cor_senha = destacar(
        cor_senha, "yellow", "Campo Senha"
    )

    cor_botao = destacar(
        botao, "green", "Campo Botao"
    )

    destaques_confirmados = aguardar_destaques_renderizados(link)
    fim_destaque = perf_counter()

    

    tempos["destaque"] = fim_destaque - inicio_destaque

    if not destaques_confirmados:
        raise RuntimeError("Não foi possível confirmar os três destaques visuais.")

    # Tempo total desde o início da navegação até a confirmação visual.
    tempos["total"] = perf_counter() - inicio_total

    print(f"\nTempo de preparação: {tempos['preparacao']:.3f}s")
    print(f"Tempo de detecção: {tempos['deteccao']:.3f}s")
    print(f"Tempo de destaque: {tempos['destaque']:.3f}s")
    print(f"Tempo total até o destaque: {tempos['total']:.3f}s")


    # Agora começa o preenchimento.

    cor_usuario.press_sequentially(usuario, delay=200)

    cor_senha.press_sequentially(senha, delay=200)


    # Registra uma evidência visual dos elementos identificados.
    link.screenshot(path = 'campos_login_detectados.png', full_page = True)

    # Registra o estado da aplicação antes da tentativa de login.
    url_inicial = link.url

    estado_antes = coletar_estado(link)
    #print(f"estado antes: {estado_antes}")

    # Executa a tentativa de login.
    cor_botao.click()

    resultado_login = aguardar_resultado_login(link, mensagens_antes = estado_antes["mensagens"], timeout=20)

    if resultado_login is None:
        print("Nenhuma evidência de sucesso ou erro foi encontrado no tempo limite")
    else: 
        print(f"Resultado inicial identificado: {resultado_login.upper()}")

   # Aguarda o término das alterações provocadas pelo login.
    estabilizou = esperar_pagina_estavel(link, timeout=5)

    if not estabilizou:
        print("Página não estabilizou no tempo limite")

    
    # Registra o estado da aplicação após a tentativa de login.
    estado_depois = coletar_estado(link)
    url_final = link.url
    #print(f"Estado Depois: {estado_depois}")


    # Analisa as evidências coletadas e calcula a pontuação.
    pontos, evidencias, fatores = avaliar_login(
                link,
                estado_antes,
                estado_depois,
                cor_usuario,
                cor_senha,
                cor_botao,
                tempos["deteccao"],
                metodo,
                url_inicial,
                url_final
            )

    # Sem evidência explícita, não permite uma classificação conclusiva.
    if resultado_login is None:
        pontos = 0

        evidencias.append(
            "Nenhuma evidência explícita de sucesso ou erro "
            "foi identificada dentro do tempo limite."
        )

        fatores.append({
            "nome": "Resultado não confirmado",
            "pontos": 0,
            "detalhes": [
                "A execução terminou sem identificar uma "
                "mensagem reconhecível de sucesso ou erro."
            ]
        })


        # Destaca visualmente as mensagens identificadas.

    for fator in fatores:

        if fator["nome"] == "Indicadores de erro":

            for mensagem in fator.get("mensagens", []):

                locator = mensagem.get("locator")

                if locator is not None:
                    destacar_mensagem_erro(
                        locator,
                        mensagem["texto"]
                    )

        elif fator["nome"] == "Indicadores de sucesso":

            for mensagem in fator.get("mensagens", []):

                locator = mensagem.get("locator")

                if locator is not None:
                    destacar_mensagem_sucesso(
                        locator,
                        mensagem["texto"]
                    )

    classificacao = classificar_login(pontos)

    print(f"Pontuação: {pontos}")
    print(f"Resultado: {classificacao}")

    for evidencia in evidencias:
            print("--", evidencia)

    # Registra uma evidência visual correspondente ao resultado.
    if classificacao == "SUCESSO PROVÁVEL":
        link.screenshot(path="sucesso_provavel.png", full_page=True)

    elif classificacao == "INCONCLUSIVO":
        link.screenshot(path="inconclusivo.png", full_page=True)
            
    else:
        link.screenshot(path="falha_provavel.png", full_page=True)


    # Organiza os dados utilizados na geração do relatório.
    relatorio = {
        "url_inicial": url_inicial,
        "url_final": url_final,
        "usuario": usuario,
        "metodo_deteccao": metodo,
        "tempos": tempos,
        "deteccao_campos": {
            "Usuário": resultado["usuario"]["origem"],
            "Senha": resultado["senha"]["origem"],
            "Botão de login": resultado["botao"]["origem"]
        },

        #"estado_antes": estado_antes,
        #"estado_depois": estado_depois,

        "pontuacao": pontos,
        "resultado": classificacao,

        "evidencias": evidencias,
        "fatores": fatores,

    }
    gerar_relatorio(relatorio)


def campo_encontrados(link, usuario, senha, inicio_total):
    """
    Executa a detecção automática dos campos de autenticação
    e inicia o preenchimento do formulário.
    """

    inicio_preparacao = inicio_total
    disponivel = aguardar_formulario_disponivel(link)
    fim_preparacao = perf_counter()

    tempo_preparacao = fim_preparacao - inicio_preparacao

    if not disponivel:
        raise AssertionError("Não foi possível identificar o formulário de login no tempo limite.")

    #Mede apenas uma execução do detector

    inicio_deteccao = perf_counter()
    
    resultado = analisador_formulario_autenticacao(link)
    
    fim_deteccao = perf_counter()

    tempo_deteccao = fim_deteccao - inicio_deteccao

    print(f"Tempo de detecção: {tempo_deteccao:.3f}s")


    # Garante que os três elementos necessários foram encontrados.
    assert resultado["usuario"] is not None, "Campo usuário não encontrado"
    assert resultado["senha"] is not None, "Campo senha não encontrado"
    assert resultado["botao"] is not None, "Botão não encontrado"

    metodo = resultado["metodo"]


    print(f"Campo usuário: {resultado['usuario']['origem']}")
    print(f"Campo senha: {resultado['senha']['origem']}")
    print(f"Campo botão: {resultado['botao']['origem']}")
    print(f"Método utilizado: {metodo}")

    tempos = {
        "preparacao": tempo_preparacao,
        "deteccao": tempo_deteccao
    }

    preencher_formulario(resultado, usuario, senha,resultado["botao"]["locator"], link, tempos, inicio_total, metodo )



def login(link, usuario, senha, inicio_total):
    """
    Controla a execução do teste de login e trata possíveis erros.
    """
    try:
        campo_encontrados(link, usuario, senha, inicio_total)
    except AssertionError as error:
        print(f"\n{error}")
    except Exception as error:
        print(f"\nErro durante a execução: {error}")
