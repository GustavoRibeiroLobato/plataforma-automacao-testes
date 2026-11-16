from datetime import datetime
from html import escape


def gerar_relatorio(dados):
    """
    Gera um relatório HTML contendo as informações,
    evidências e resultado do teste de login.
    """

    data = datetime.now().strftime("%d/%m/%Y %H:%M:%S")

    resultado = dados["resultado"]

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

        <p>
            <strong>Tempo de detecção:</strong>
            {dados["tempo_deteccao"]:.3f} segundos
        </p>

        {secao_deteccao}

        <h2>Critérios de avaliação</h2>

        <table>

            <tr>
                <th>Critério</th>
                <th>Pontos</th>
                <th>Detalhe</th>
            </tr>
    """
    #Adiciona a tabela de como os campos foram detectados
    #for elemento, origem in dados["deteccao_campos"].items():

     #   html += f"""
      #  <tr>
       #     <td>{escape(str(elemento))}</td>
        #    <td>{escape(str(origem))}</td>
        #</tr>
        #"""

    #html += """
    #</table>
    #"""

    
    # Adiciona TODOS os fatores na tabela
    for fator in dados["fatores"]:

        detalhe = fator.get("detalhe", "")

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