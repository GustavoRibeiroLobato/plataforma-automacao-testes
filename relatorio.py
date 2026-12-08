from datetime import datetime
from html import escape


def gerar_relatorio(dados):
    """
    Gera um relatório HTML contendo as informações,
    evidências e resultado do teste de login.
    """

    data = datetime.now().strftime("%d/%m/%Y %H:%M:%S")

    resultado = dados["resultado"]
    tempos = dados.get("tempos", {})


    # Define uma classe CSS de acordo com o resultado
    if resultado == "SUCESSO PROVÁVEL":
        classe_resultado = "sucesso"
    elif resultado == "FALHA PROVÁVEL":
        classe_resultado = "falha"
    else:
        classe_resultado = "inconclusivo"

    # A origem individual de cada campo permite identificar combinações
    # de estratégias. O get() mantém compatibilidade com relatórios antigos.

    linhas_deteccao = ""

    for elemento, origem in dados.get("deteccao_campos", {}).items():

        linhas_deteccao += f"""
            <tr>
                <td>{escape(str(elemento))}</td>
                <td>{escape(str(origem))}</td>
            </tr>
        """

    secao_deteccao = ""
    if linhas_deteccao:
        secao_deteccao = f"""
        <h2>Estratégias de detecção dos elementos</h2>
        <table>
            <tr>
                <th>Elemento</th>
                <th>Estratégia utilizada</th>
            </tr>
            {linhas_deteccao}
        </table>
        """

        # Identifica mensagens de erro consideradas na avaliação.
    linhas_mensagens = ""

    for fator in dados.get("fatores", []):

        if fator["nome"] == "Indicadores de erro":

            for mensagem in fator.get("mensagens", []):

                linhas_mensagens += f"""
                    <tr>
                        <td>{escape(str(mensagem.get("texto", "")))}</td>
                        <td>{escape(str(mensagem.get("situacao", "Identificada")))}</td>
                        <td>Sim</td>
                    </tr>
                """

    secao_mensagens = ""

    if linhas_mensagens:
        secao_mensagens = f"""
        <h2>Mensagens de erro identificadas</h2>

        <table>
            <tr>
                <th>Indicador</th>
                <th>Situação</th>
                <th>Considerado na avaliação?</th>
            </tr>

            {linhas_mensagens}
        </table>
        """
    linhas_sucesso = ""

    for fator in dados.get("fatores", []):

        if fator["nome"] in (
            "Indicadores de sucesso",
            "Indicador de sucesso"
        ):

            for mensagem in fator.get("mensagens", []):
                linhas_sucesso += f"""
                    <tr>
                        <td>{escape(str(mensagem.get("texto", "")))}</td>
                        <td>{escape(str(mensagem.get("situacao", "Identificado")))}</td>
                        <td>Sim</td>
                    </tr>
                """

    secao_sucesso = ""

    if linhas_sucesso:
        secao_sucesso = f"""
        <h2>Indicadores de sucesso identificados</h2>

        <table>
            <tr>
                <th>Indicador</th>
                <th>Situação</th>
                <th>Considerado na avaliação?</th>
            </tr>

            {linhas_sucesso}
        </table>
        """

    def formatar_tempo(chave):
        valor = tempos.get(chave)

        if valor is None:
            return "Não registrado"

        return f"{valor:.3f} s"
    
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">

        <title>Relatório de Teste de Login</title>

        <style>

            body {{
                font-family: Arial, sans-serif;
                margin: 40px;
                color: #333;
            }}

            h1 {{
                color: #333;
            }}

            h2 {{
                margin-top: 30px;
            }}

            .sucesso {{
                color: green;
                font-weight: bold;
            }}

            .falha {{
                color: red;
                font-weight: bold;
            }}

            .inconclusivo {{
                color: orange;
                font-weight: bold;
            }}

            table {{
                border-collapse: collapse;
                width: 100%;
                margin-top: 15px;
            }}

            th, td {{
                border: 1px solid #ccc;
                padding: 10px;
                text-align: left;
            }}

            th {{
                background: #eee;
            }}

            .pontuacao {{
                font-size: 20px;
                font-weight: bold;
            }}

            .evidencias {{
                margin-top: 10px;
            }}

        </style>

    </head>

    <body>

        <h1>Relatório de Teste de Login</h1>

        <hr>

        <h2>Informações do teste</h2>

        <p>
            <strong>Data:</strong>
            {data}
        </p>

        <p>
            <strong>URL inicial:</strong>
            {escape(str(dados["url_inicial"]))}
        </p>

        <p>
            <strong>URL final:</strong>
            {escape(str(dados["url_final"]))}
        </p>

        <p>
            <strong>Usuário:</strong>
            {escape(str(dados["usuario"]))}
        </p>

        <p>
            <strong>Método de detecção:</strong>
            {escape(str(dados["metodo_deteccao"]))}
        </p>

        <h2>Desempenho da execução</h2>

        <table>
            <tr>
                <th>Métrica</th>
                <th>Tempo</th>
            </tr>

            <tr>
                <td>Preparação da página</td>
                <td>{formatar_tempo("preparacao")}</td>
            </tr>

            <tr>
                <td>Detecção dos elementos</td>
                <td>{formatar_tempo("deteccao")}</td>
            </tr>

            <tr>
                <td>Destaque visual</td>
                <td>{formatar_tempo("destaque")}</td>
            </tr>

            <tr>
                <td><strong>Tempo total até o destaque</strong></td>
                <td><strong>{formatar_tempo("total")}</strong></td>
            </tr>
        </table>

        {secao_deteccao}

        {secao_mensagens}

        {secao_sucesso}

        <h2>Critérios de avaliação</h2>

        <table>

            <tr>
                <th>Critério</th>
                <th>Pontos</th>
                <th>Detalhe</th>
            </tr>
    """
    
    # Adiciona TODOS os fatores na tabela
    for fator in dados["fatores"]:

        detalhe = fator.get("detalhe", fator.get("detalhes", ""))

        if isinstance(detalhe, list):
            detalhe = ", ".join(str(item) for item in detalhe)

        html += f"""
            <tr>
                <td>{escape(str(fator["nome"]))}</td>
                <td>{fator["pontos"]}</td>
                <td>{escape(str(detalhe))}</td>
            </tr>
        """

    # Continua o HTML depois de adicionar os fatores
    html += f"""

        </table>


        <h2>Resultado</h2>

        <p class="pontuacao">
            Pontuação: {dados["pontuacao"]}
        </p>

        <p>
            <strong>Classificação:</strong>
            <span class="{classe_resultado}">
                {escape(str(resultado))}
            </span>
        </p>


        <h2>Evidências</h2>

        <ul class="evidencias">
    """

    # Adiciona todas as evidências
    for evidencia in dados["evidencias"]:

        html += f"""
            <li>
                {escape(str(evidencia))}
            </li>
        """

    html += """

        </ul>

    </body>
    </html>
    """

    with open(
        "relatorio_login.html",
        "w",
        encoding="utf-8"
    ) as arquivo:

        arquivo.write(html)