from palavras_chave import PALAVRAS

def procurar_palavras(texto, palavras):
    """
    Procura palavras-chave em um texto, ignorando diferenças
    entre letras maiúsculas e minúsculas.
    """

    texto = texto.lower()

    encontradas = []

    for palavra in palavras:

        if palavra.lower() in texto:
            encontradas.append(palavra)

    return encontradas


def avaliar_login(link, estado_antes, estado_depois,
                  campo_usuario, campo_senha, botao, tempo_deteccao, metodo, url_inicial, url_final):
    """
    Avalia o resultado da tentativa de login com base em
    diferentes evidências coletadas durante o teste.

    Cada evidência contribui positiva ou negativamente para
    a pontuação final.
    """

    pontos = 0
    evidencias = []
    fatores = []

        # 1. Indicadores de erro em mensagens visíveis

    mensagens_antes = estado_antes.get("mensagens", [])
    mensagens_depois = estado_depois.get("mensagens", [])

    mensagens_analisadas = []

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

        mensagem = dict(depois)

        if mensagem_anterior is None:
            mensagem["situacao"] = "NOVA"

        elif (
            mensagem_anterior["texto"] != depois["texto"]
            or mensagem_anterior["classe"] != depois["classe"]
        ):
            mensagem["situacao"] = "ALTERADA"

        else:
            mensagem["situacao"] = "PREEXISTENTE"

        mensagens_analisadas.append(mensagem)

    # Somente mensagens novas ou alteradas podem influenciar
    # a avaliação de erro.
    mensagens_relevantes = [
        mensagem for mensagem in mensagens_analisadas
        if mensagem["situacao"] in ("NOVA", "ALTERADA")
    ]

    erros = procurar_palavras(
        " ".join(
            mensagem["texto"]
            for mensagem in mensagens_relevantes
        ),
        PALAVRAS["erro"]
    )

    mensagens_de_erro = [
        mensagem for mensagem in mensagens_relevantes
        if procurar_palavras(mensagem["texto"], PALAVRAS["erro"])
    ]

    if erros:

        pontos -= 10

        fatores.append({
            "nome": "Indicadores de erro",
            "pontos": -10,
            "detalhe": erros,
            "mensagens": mensagens_de_erro
        })

        evidencias.append(
            f"Indicadores de erro encontrados: {erros}"
        )


    # 2. Indicadores de sucesso

    sucessos = procurar_palavras(
        " ".join(
            mensagem["texto"]
            for mensagem in mensagens_relevantes
        ),
        PALAVRAS["sucesso"]
    )

    mensagens_de_sucesso = [
        mensagem for mensagem in mensagens_relevantes
        if procurar_palavras(
            mensagem["texto"],
            PALAVRAS["sucesso"]
        )
    ]

    if sucessos:

        pontos += 10

        fatores.append({
            "nome": "Indicadores de sucesso",
            "pontos": 10,
            "detalhe": sucessos,
            "mensagens": mensagens_de_sucesso
        })

        evidencias.append(
            f"Indicadores de sucesso encontrados: {sucessos}"
        )

    # 3. Verifica se o formulário antigo ainda está visível
    try:
        usuario_visivel = campo_usuario.is_visible()
        senha_visivel = campo_senha.is_visible()
        botao_visivel = botao.is_visible()

        if usuario_visivel and senha_visivel and botao_visivel:
            pontos -= 3

            fatores.append({
                "nome": "Formulário continua visível",
                "pontos": -3
            })

            evidencias.append("Formulário de login continua visível")

        elif not usuario_visivel and not senha_visivel and not botao_visivel:
            pontos += 3

            fatores.append({
                "nome": "Formulário desapareceu",
                "pontos": 3
            })

            evidencias.append("Formulário de login não está mais visível")
        
        else:

            fatores.append({
                "nome": "Formulário parcialmente visível",
                "pontos": 0
            })

            evidencias.append("Apenas parte dos elementos do formulário desapareceu")

    except Exception:
        pontos += 2
        evidencias.append("Elementos do formulário anterior não estão mais disponíveis")

    # 4. Mudança na quantidade de elementos
    diferenca_elementos = abs(
        estado_depois["elementos"] -
        estado_antes["elementos"]
    )

    if diferenca_elementos >= 5:
        pontos += 1

        fatores.append({
            "nome": "Mudança na quantidade de elementos",
            "pontos": 1,
            "detalhe": diferenca_elementos
        })
        
        evidencias.append(
            f"Quantidade de elementos mudou significativamente: "
            f"{diferenca_elementos}"
        )

    # 5. Mudança no conteúdo textual
    if estado_antes["texto"] != estado_depois["texto"]:
        
        pontos += 1

        fatores.append({
            "nome": "Mudança no conteúdo textual",
            "pontos": 1
        })

        evidencias.append("Conteúdo textual da página mudou")

    # 6. Mudança na altura
    if estado_antes["altura"] != estado_depois["altura"]:
        pontos += 1

        fatores.append({
            "nome": "Mudança na altura",
            "pontos": 1
        })
    
        evidencias.append("Altura da página mudou")

    # 7. Mudança de URL

    if url_inicial != url_final:

        fatores.append({
            "nome": "Mudança de URL",
            "pontos": 0,
            "detalhe": f"{url_inicial} → {url_final}"
        })

        evidencias.append(
            f"URL mudou de {url_inicial} para {url_final}"
        )

    else:

        fatores.append({
        "nome": "URL permaneceu a mesma",
        "pontos": 0,
        "detalhe": url_final
        })

        evidencias.append(
            "URL permaneceu a mesma"
        )


        # 8. Prioridade para mensagens explícitas de erro

    if erros:
        pontos = min(pontos, -5)

        evidencias.append(
            "Regra de prioridade aplicada: "
            "mensagem explícita de erro impede "
            "a classificação como sucesso provável."
        )
        

    return pontos, evidencias, fatores


def classificar_login(pontos):
    """
    Classifica o resultado do login com base na pontuação obtida.
    """

    if pontos >= 5:
        
        return "SUCESSO PROVÁVEL"

    elif pontos <= -5:
        return "FALHA PROVÁVEL"

    else:
        return "INCONCLUSIVO"