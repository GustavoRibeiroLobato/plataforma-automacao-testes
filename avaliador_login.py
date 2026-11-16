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

    novas_mensagens = []

    for depois in mensagens_depois:
        mensagem_anterior = next(
            (
                antes for antes in mensagens_antes
                if antes["id"] == depois["id"]
                and antes["seletor"] == depois["seletor"]
            ),
            None
        )

        # Considera nova quando o elemento não existia antes
        # ou quando seu texto ou sua classe foram alterados.
        if (
            mensagem_anterior is None
            or mensagem_anterior["texto"] != depois["texto"]
            or mensagem_anterior["classe"] != depois["classe"]
        ):
            novas_mensagens.append(depois["texto"])

    erros = procurar_palavras(
        " ".join(novas_mensagens),
        PALAVRAS["erro"]
    )

    if erros:

        pontos -= 10

        fatores.append({
            "nome": "Indicadores de erro",
            "pontos": -10,
            "detalhe": erros,
            "mensagens": novas_mensagens
        })

        evidencias.append(
            f"Indicadores de erro encontrados: {erros}"
        )


    # 2. Indicadores de sucesso

    sucessos = procurar_palavras(
        estado_depois["texto"],
        PALAVRAS["sucesso"]
    )

    if sucessos:

        pontos += 10

        fatores.append({
            "nome": "Indicadores de sucesso",
            "pontos": 10,
            "detalhe": sucessos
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

        else:
            pontos += 3

            fatores.append({
                "nome": "Formulário desapareceu",
                "pontos": 3
            })

            evidencias.append("Formulário de login não está mais visível")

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

        pontos += 2

        fatores.append({
            "nome": "Mudança de URL",
            "pontos": 2,
            "detalhe": f"{url_inicial} → {url_final}"
        })

        evidencias.append(
            f"URL mudou de {url_inicial} para {url_final}"
        )

    else:

        evidencias.append(
            "URL permaneceu a mesma"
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