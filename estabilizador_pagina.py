from time import sleep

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
    Coleta mensagens exibidas em elementos normalmente
    utilizados para apresentar erros ou notificações.
    """

    seletores = [
        '[role="alert"]',
        '[aria-live]',
        '[id*="error" i]',
        '[class*="error" i]',
        '.alert',
        '.invalid'
    ]

    mensagens = []

    for seletor in seletores:

        elementos = page.locator(seletor)

        try:
            quantidade = elementos.count()
        except Exception:
            continue

        for i in range(quantidade):

            elemento = elementos.nth(i)

            try:
                if elemento.is_visible():

                    texto = elemento.inner_text().strip()

                    if not texto:
                        continue

                    mensagem = {
                        "seletor": seletor,
                        "id": elemento.get_attribute("id"),
                        "classe": elemento.get_attribute("class"),
                        "texto": texto
                    }

                    # Evita registrar o mesmo elemento mais de uma vez.
                    if mensagem not in mensagens:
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
            # Durante uma navegação, o DOM pode ficar temporariamente
            # indisponível. Nesse caso, reinicia a contagem de estabilidade.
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


        # Considera a página estável após atingir a quantidade
        # definida de verificações consecutivas sem alterações.
        if iguais >= estabilidade:
            print("\nPágina estabilizada.\n")
            return True

        sleep(intervalo)

    print("Tempo limite atingido ao esperar estabilização.")
    return False