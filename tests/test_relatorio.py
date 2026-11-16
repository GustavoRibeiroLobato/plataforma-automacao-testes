import relatorio


def dados_minimos(**extras):
    dados = {
        "resultado": "SUCESSO PROVÁVEL",
        "url_inicial": "https://exemplo.com/login",
        "url_final": "https://exemplo.com/dashboard",
        "usuario": "aluno",
        "metodo_deteccao": "Detecção híbrida",
        "tempo_deteccao": 0.1234,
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
    assert "0.123 segundos" in conteudo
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
