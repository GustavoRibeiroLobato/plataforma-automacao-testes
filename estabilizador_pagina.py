from time import sleep
from palavras_chave import PALAVRAS

def coletar_estado(page):
    """
    Coleta informações do estado atual da página.

    Os dados coletados são utilizados para comparar a página
    antes e depois da tentativa de login.
    """
    texto = page.evaluate(
        "() => document.body.innerText"
    )
    return {
        "elementos": page.locator("*").count(),

        "altura": page.evaluate(
            "() => document.body.scrollHeight"
        ),
        "texto": texto,
        "texto_tamanho": len(texto),
        "mensagens": coletar_mensagens_visiveis(page)
    }


def coletar_mensagens_visiveis(page):
    """
    Coleta mensagens visíveis utilizadas como indicadores
    de erro ou sucesso, evitando registrar o mesmo elemento
    mais de uma vez.
    """

    seletores = [
        '[role="alert"]',
        '[aria-live]',
        '[role="status"]',
        '[id*="error" i]',
        '[class*="error" i]',
        '.alert',
        '.invalid',
        'a, button, [role="button"]',
        'h1, h2, h3, h4, p'
    ]

    seletor_combinado = ", ".join(seletores)
    elementos = page.locator(seletor_combinado)

    mensagens = []

    for i in range(elementos.count()):

        elemento = elementos.nth(i)

        try:
            if not elemento.is_visible():
                continue

            texto = elemento.inner_text().strip()

            if not texto:
                continue

            texto_lower = texto.lower()

            possui_sucesso = any(
                palavra.lower() in texto_lower
                for palavra in PALAVRAS["sucesso"]
            )

            possui_erro = any(
                palavra.lower() in texto_lower
                for palavra in PALAVRAS["erro"]
            )

            # Identifica qual seletor corresponde ao elemento.
            seletor = elemento.evaluate(
                """
                (el, seletores) =>
                    seletores.find(seletor => el.matches(seletor))
                """,
                seletores
            )

            # Links e botões só são considerados indicadores
            # quando apresentam uma palavra de sucesso.
            if seletor == 'a, button, [role="button"]':
                if not possui_sucesso:
                    continue

            # Títulos e parágrafos precisam apresentar
            # uma palavra de sucesso ou erro.
            if seletor == 'h1, h2, h3, h4, p':
                if not (possui_sucesso or possui_erro):
                    continue

            mensagem = {
                "seletor": seletor,
                "indice": i,
                "id": elemento.get_attribute("id"),
                "classe": elemento.get_attribute("class"),
                "texto": texto,
                "locator": elemento
            }

            mensagens.append(mensagem)

        except Exception:
            continue

    return mensagens


def esperar_pagina_estavel(page,
                         intervalo=0.2,
                         estabilidade=3,
                         timeout=10):

    """
    Aguarda até que o estado estrutural da página permaneça
    estável por várias verificações consecutivas.

    A estabilidade é determinada pela quantidade de elementos,
    altura da página e tamanho do conteúdo textual.
    """

    import time

    inicio = time.time()

    ultimo_estado = None
    iguais = 0

    while time.time() - inicio < timeout:

        try:
            estado = coletar_estado(page)


        except Exception:
            # Durante uma navegação, o DOM pode ficar temporariamente  indisponível. Nesse caso, reinicia a contagem de estabilidade.
            iguais = 0
            sleep(intervalo)
            continue

        estado_comparacao = {
            "elementos": estado["elementos"],
            "altura": estado["altura"],
            "texto_tamanho": estado["texto_tamanho"]
        }

        if estado_comparacao == ultimo_estado:
            iguais += 1
        else:
            iguais = 0
            ultimo_estado = estado_comparacao


        # Considera a página estável após atingir a quantidade definida de verificações consecutivas sem alterações.
        if iguais >= estabilidade:
            print("\nPágina estabilizada.\n")
            return True

        sleep(intervalo)

    print("Tempo limite atingido ao esperar estabilização.")
    return False


def aguardar_resultado_login(page, timeout=20, intervalo=0.3, mensagens_antes=None):
    """
    Aguarda até encontrar uma evidência de sucesso ou erro
    após a tentativa de autenticação.

    Mensagens que já existiam antes do clique são ignoradas,
    desde que permaneçam inalteradas.

    Retorna:
        "sucesso": quando encontra um indicador de sucesso.
        "erro": quando encontra um indicador de erro.
        None: quando nenhuma evidência é encontrada no prazo.
    """

    import time

    if mensagens_antes is None:
        mensagens_antes = []

    inicio = time.perf_counter()

    while time.perf_counter() - inicio < timeout:

        try:
            mensagens_depois = coletar_mensagens_visiveis(page)

            mensagens_relevantes = []

            for depois in mensagens_depois:

                mensagem_anterior = next(
                    (
                        antes for antes in mensagens_antes
                        if antes["seletor"] == depois["seletor"]
                        and (
                            (
                                depois.get("id")
                                and antes.get("id") == depois.get("id")
                            )
                            or (
                                not depois.get("id")
                                and not antes.get("id")
                                and antes.get("indice") == depois.get("indice")
                            )
                        )
                    ),
                    None
                )

                # Mensagem que não existia antes do clique.
                if mensagem_anterior is None:
                    mensagens_relevantes.append(depois)

                # Mensagem que já existia, mas teve texto ou classe alterados.
                elif (
                    mensagem_anterior["texto"] != depois["texto"]
                    or mensagem_anterior["classe"] != depois["classe"]
                ):
                    mensagens_relevantes.append(depois)

            textos = [
                mensagem["texto"].lower()
                for mensagem in mensagens_relevantes
            ]

            possui_erro = any(
                palavra.lower() in texto
                for texto in textos
                for palavra in PALAVRAS["erro"]
            )

            possui_sucesso = any(
                palavra.lower() in texto
                for texto in textos
                for palavra in PALAVRAS["sucesso"]
            )

            # O erro tem prioridade caso os dois indicadores apareçam.
            if possui_erro:
                return "erro"

            if possui_sucesso:
                return "sucesso"

        except Exception:
            pass

        sleep(intervalo)

    return None