import relatorio


def dados_minimos(**extras):
    dados = {
        "resultado": "SUCESSO PROVÁVEL",
        "url_inicial": "https://exemplo.com/login",
        "url_final": "https://exemplo.com/dashboard",
        "usuario": "aluno",
        "metodo_deteccao": "Detecção híbrida",
        "tempos": {
            "preparacao": 0.4567,
            "deteccao": 0.1234,
            "destaque": 0.0789,
            "total": 0.6590,
        },
        "fatores": [{"nome": "Indicador de sucesso", "pontos": 10, "detalhe": ["welcome", "dashboard"]}],
        "pontuacao": 10,
        "evidencias": ["Acesso confirmado"],
    }
    dados.update(extras)
    return dados


def test_gerar_relatorio_cria_html_com_dados(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    relatorio.gerar_relatorio(dados_minimos())
    arquivo = tmp_path / "relatorio_login.html"
    conteudo = arquivo.read_text(encoding="utf-8")
    assert arquivo.exists()
    assert "Relatório de Teste de Login" in conteudo
    assert "0.457 s" in conteudo
    assert "0.123 s" in conteudo
    assert "0.079 s" in conteudo
    assert "0.659 s" in conteudo
    assert "Preparação da página" in conteudo
    assert "Detecção dos elementos" in conteudo
    assert "Destaque visual" in conteudo
    assert "Tempo total até o destaque" in conteudo
    assert 'class="sucesso"' in conteudo
    assert "welcome, dashboard" in conteudo


def test_gerar_relatorio_exibe_origem_individual_de_cada_elemento(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    dados = dados_minimos(deteccao_campos={
        "Usuário": "Label - Email",
        "Senha": "Placeholder - Senha",
        "Botão de login": "Estrutura (button)",
    })
    relatorio.gerar_relatorio(dados)
    conteudo = (tmp_path / "relatorio_login.html").read_text(encoding="utf-8")
    assert "Estratégias de detecção dos elementos" in conteudo
    assert "Label - Email" in conteudo
    assert "Placeholder - Senha" in conteudo
    assert "Estrutura (button)" in conteudo


def test_gerar_relatorio_escapa_conteudo_html(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    dados = dados_minimos(
        usuario="<usuario>",
        url_inicial="https://exemplo.com/?a=1&b=2",
        deteccao_campos={"<Campo>": "<script>alert(1)</script>"},
        fatores=[{"nome": "<critério>", "pontos": 1, "detalhe": "<detalhe>"}],
        evidencias=["<evidência>"],
    )
    relatorio.gerar_relatorio(dados)
    conteudo = (tmp_path / "relatorio_login.html").read_text(encoding="utf-8")
    assert "&lt;usuario&gt;" in conteudo
    assert "?a=1&amp;b=2" in conteudo
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in conteudo
    assert "&lt;critério&gt;" in conteudo
    assert "&lt;evidência&gt;" in conteudo


def test_gerar_relatorio_antigo_funciona_sem_deteccao_campos(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    relatorio.gerar_relatorio(dados_minimos())
    conteudo = (tmp_path / "relatorio_login.html").read_text(encoding="utf-8")
    assert "Critérios de avaliação" in conteudo
    assert "Estratégias de detecção dos elementos" not in conteudo


def test_gerar_relatorio_define_classe_de_falha_e_inconclusivo(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    dados = dados_minimos(resultado="FALHA PROVÁVEL")
    relatorio.gerar_relatorio(dados)
    conteudo = (tmp_path / "relatorio_login.html").read_text(encoding="utf-8")
    assert 'class="falha"' in conteudo

    dados["resultado"] = "INCONCLUSIVO"
    relatorio.gerar_relatorio(dados)
    conteudo = (tmp_path / "relatorio_login.html").read_text(encoding="utf-8")
    assert 'class="inconclusivo"' in conteudo



def test_gerar_relatorio_exibe_multiplos_indicadores_de_sucesso(
    tmp_path, monkeypatch
):
    monkeypatch.chdir(tmp_path)

    dados = dados_minimos(
        fatores=[
            {
                "nome": "Indicadores de sucesso",
                "pontos": 10,
                "detalhe": ["log out", "successfully logged in"],
                "mensagens": [
                    {
                        "texto": "Log out",
                        "situacao": "Nova mensagem"
                    },
                    {
                        "texto": "Congratulations student. You successfully logged in!",
                        "situacao": "Nova mensagem"
                    }
                ]
            }
        ],
        pontuacao=10
    )

    relatorio.gerar_relatorio(dados)

    conteudo = (
        tmp_path / "relatorio_login.html"
    ).read_text(encoding="utf-8")

    assert "Indicadores de sucesso identificados" in conteudo
    assert "Log out" in conteudo
    assert "Congratulations student. You successfully logged in!" in conteudo
    assert conteudo.count("<tr>") >= 3
    assert "Pontuação: 10" in conteudo
    assert "<td>10</td>" in conteudo


def test_gerar_relatorio_nao_exibe_secao_sem_mensagens_de_sucesso(
    tmp_path, monkeypatch
):
    monkeypatch.chdir(tmp_path)

    dados = dados_minimos(
        fatores=[
            {
                "nome": "Mudança de URL",
                "pontos": 2,
                "detalhe": "URL alterada"
            }
        ]
    )

    relatorio.gerar_relatorio(dados)

    conteudo = (
        tmp_path / "relatorio_login.html"
    ).read_text(encoding="utf-8")

    assert "Indicadores de sucesso identificados" not in conteudo


def test_gerar_relatorio_escapa_html_dos_indicadores_de_sucesso(
    tmp_path, monkeypatch
):
    monkeypatch.chdir(tmp_path)

    dados = dados_minimos(
        fatores=[
            {
                "nome": "Indicadores de sucesso",
                "pontos": 10,
                "detalhe": ["welcome"],
                "mensagens": [
                    {
                        "texto": "<script>alert('teste')</script>",
                        "situacao": "Nova mensagem"
                    }
                ]
            }
        ]
    )

    relatorio.gerar_relatorio(dados)

    conteudo = (
        tmp_path / "relatorio_login.html"
    ).read_text(encoding="utf-8")

    assert "&lt;script&gt;" in conteudo
    assert "<script>alert('teste')</script>" not in conteudo
