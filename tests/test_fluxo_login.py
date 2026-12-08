import pytest
import teste_login
from conftest import LocatorFake


class PageFake:
    def __init__(self):
        self.waits = []
        self.locator_calls = []

    def locator(self, seletor):
        self.locator_calls.append(seletor)
        return LocatorFake(quantidade=2)

    def wait_for_timeout(self, tempo):
        self.waits.append(tempo)


class LocatorDestaqueFake:
    def __init__(self):
        self.wait_args = []
        self.scripts = []

    def wait_for(self, **kwargs):
        self.wait_args.append(kwargs)

    def evaluate(self, script, argumento = None):
        self.scripts.append((script, argumento))


def test_destacar_aguarda_visibilidade_e_aplica_estilo():
    locator = LocatorDestaqueFake()
    resultado = teste_login.destacar(locator, "red", "Campo Usuario")

    assert resultado is locator
    assert locator.wait_args == [{"state": "visible"}]
    script, argumento = locator.scripts[0]
    assert "outline" in script
    assert argumento == {"cor": "red", "texto": "Campo Usuario"}


def test_campo_encontrados_encaminha_locators_e_origens_para_preenchimento(monkeypatch):
    page = PageFake()
    usuario = LocatorFake(atributos={"id": "email", "name": "email", "placeholder": "Email"})
    senha = LocatorFake(atributos={"id": "password", "name": "password", "placeholder": "Senha"})
    botao = LocatorFake()
    resultado = {
        "usuario": {"locator": usuario, "origem": "Label - Email"},
        "senha": {"locator": senha, "origem": "Placeholder - Senha"},
        "botao": {"locator": botao, "origem": "Estrutura (button)"},
        "metodo": "Detecção híbrida",
    }
    monkeypatch.setattr(teste_login, "aguardar_formulario_disponivel", lambda link: True)
    monkeypatch.setattr(teste_login, "analisador_formulario_autenticacao", lambda link: resultado)
    monkeypatch.setattr(teste_login, "perf_counter", iter([1.25, 1.30, 1.35]).__next__)
    chamadas = []
    monkeypatch.setattr(teste_login, "preencher_formulario", lambda *args: chamadas.append(args))

    teste_login.campo_encontrados(page, "aluno", "senha-secreta", 1.0)

    assert len(chamadas) == 1
    args = chamadas[0]
    assert args[0] is resultado
    assert args[1:4] == ("aluno", "senha-secreta", botao)
    assert args[5] == {"preparacao": pytest.approx(0.25), "deteccao": pytest.approx(0.05)}
    assert args[6] == 1.0
    assert args[7] == "Detecção híbrida"


def test_campo_encontrados_interrompe_se_elemento_obrigatorio_nao_for_encontrado(monkeypatch):
    page = PageFake()
    resultado = {
        "usuario": {"locator": LocatorFake(), "origem": "Label - Email"},
        "senha": {"locator": LocatorFake(), "origem": "Placeholder - Senha"},
        "botao": None,
        "metodo": "Detecção híbrida",
    }
    monkeypatch.setattr(teste_login, "aguardar_formulario_disponivel", lambda link: True)
    monkeypatch.setattr(teste_login, "analisador_formulario_autenticacao", lambda link: resultado)
    monkeypatch.setattr(teste_login, "perf_counter", iter([1.1, 1.2, 1.25]).__next__)

    with pytest.raises(AssertionError, match="Botão não encontrado"):
        teste_login.campo_encontrados(page, "aluno", "senha", 1.0)


def test_login_trata_falha_de_deteccao_sem_propagar_assertion(monkeypatch, capsys):
    def falha(*args):
        raise AssertionError("Campo usuário não encontrado")

    monkeypatch.setattr(teste_login, "campo_encontrados", falha)
    teste_login.login(None, "aluno", "senha", 1.0)
    assert "Campo usuário não encontrado" in capsys.readouterr().out


def test_login_trata_erro_inesperado_sem_propagar_excecao(monkeypatch, capsys):
    def falha(*args):
        raise RuntimeError("erro de execução")

    monkeypatch.setattr(teste_login, "campo_encontrados", falha)
    teste_login.login(None, "aluno", "senha", 1.0)
    assert "erro de execução" in capsys.readouterr().out


def test_preencher_formulario_encaminha_origem_individual_para_relatorio(monkeypatch):
    class AcaoFake:
        def __init__(self):
            self.preenchimentos = []
            self.cliques = 0

        def press_sequentially(self, valor, delay):
            self.preenchimentos.append((valor, delay))

        def click(self):
            self.cliques += 1

    class PaginaFake:
        url = "https://exemplo.com/login"

        def __init__(self):
            self.carregamentos = []
            self.capturas = []

        def wait_for_load_state(self, estado):
            self.carregamentos.append(estado)

        def screenshot(self, **kwargs):
            self.capturas.append(kwargs)

    usuario_locator, senha_locator, botao_locator = LocatorFake(), LocatorFake(), LocatorFake()
    resultado = {
        "usuario": {"locator": usuario_locator, "origem": "Label - Email"},
        "senha": {"locator": senha_locator, "origem": "Placeholder - Senha"},
        "botao": {"locator": botao_locator, "origem": "Estrutura (button)"},
        "metodo": "Detecção híbrida",
    }
    pagina = PaginaFake()
    acoes = {"Campo Usuario": AcaoFake(), "Campo Senha": AcaoFake(), "Campo Botao": AcaoFake()}
    monkeypatch.setattr(teste_login, "destacar", lambda locator, cor, texto: acoes[texto])
    monkeypatch.setattr(teste_login, "aguardar_destaques_renderizados", lambda page: True)
    monkeypatch.setattr(teste_login, "perf_counter", iter([10.0, 10.15, 11.0]).__next__)
    estados = iter([
        {
            "elementos": 10,
            "altura": 500,
            "texto": "Login",
            "texto_tamanho": 5,
            "mensagens": []
        },
        {
            "elementos": 20,
            "altura": 700,
            "texto": "Dashboard",
            "texto_tamanho": 9,
            "mensagens": []
        },
    ])
    
    monkeypatch.setattr(teste_login, "coletar_estado", lambda page: next(estados))
    monkeypatch.setattr(teste_login, "esperar_pagina_estavel", lambda page, **kwargs: True)
    monkeypatch.setattr(teste_login,"aguardar_resultado_login", lambda page, **kwargs: "sucesso")
    monkeypatch.setattr(teste_login, "avaliar_login", lambda *args: (7, ["Acesso confirmado"], [{"nome": "URL", "pontos": 2}]))
    monkeypatch.setattr(teste_login, "classificar_login", lambda pontos: "SUCESSO PROVÁVEL")
    relatorios = []
    monkeypatch.setattr(teste_login, "gerar_relatorio", lambda dados: relatorios.append(dados))

    teste_login.preencher_formulario(
        resultado, "aluno", "senha", botao_locator, pagina, {"preparacao": 0.4, "deteccao": 0.05}, 9.0, "Detecção híbrida"
    )

    assert acoes["Campo Usuario"].preenchimentos == [("aluno", 200)]
    assert acoes["Campo Senha"].preenchimentos == [("senha", 200)]
    assert acoes["Campo Botao"].cliques == 1
    assert len(relatorios) == 1
    assert relatorios[0]["deteccao_campos"] == {
        "Usuário": "Label - Email",
        "Senha": "Placeholder - Senha",
        "Botão de login": "Estrutura (button)",
    }
    assert relatorios[0]["metodo_deteccao"] == "Detecção híbrida"
    assert relatorios[0]["tempos"] == {
        "preparacao": 0.4,
        "deteccao": 0.05,
        "destaque": pytest.approx(0.15),
        "total": pytest.approx(2.0),
    }


def test_preencher_formulario_continua_com_evidencia_sem_estabilizacao(
    monkeypatch
):
    class AcaoFake:
        def press_sequentially(self, valor, delay):
            pass

        def click(self):
            pass

    class PaginaFake:
        url = "https://exemplo.com/login"

        def screenshot(self, **kwargs):
            pass

    usuario_locator = LocatorFake()
    senha_locator = LocatorFake()
    botao_locator = LocatorFake()

    resultado = {
        "usuario": {
            "locator": usuario_locator,
            "origem": "Label - Email"
        },
        "senha": {
            "locator": senha_locator,
            "origem": "Placeholder - Senha"
        },
        "botao": {
            "locator": botao_locator,
            "origem": "Estrutura"
        },
        "metodo": "Detecção híbrida"
    }

    acoes = {
        "Campo Usuario": AcaoFake(),
        "Campo Senha": AcaoFake(),
        "Campo Botao": AcaoFake()
    }

    monkeypatch.setattr(
        teste_login,
        "destacar",
        lambda locator, cor, texto: acoes[texto]
    )

    monkeypatch.setattr(
        teste_login,
        "aguardar_destaques_renderizados",
        lambda page: True
    )

    monkeypatch.setattr(
        teste_login,
        "aguardar_resultado_login",
        lambda page, **kwargs: "sucesso"
    )

    monkeypatch.setattr(
        teste_login,
        "esperar_pagina_estavel",
        lambda page, **kwargs: False
    )

    estados = iter([
        {
            "elementos": 10,
            "altura": 500,
            "texto": "Login",
            "mensagens": []
        },
        {
            "elementos": 20,
            "altura": 700,
            "texto": "Logout",
            "mensagens": []
        }
    ])

    monkeypatch.setattr(
        teste_login,
        "coletar_estado",
        lambda page: next(estados)
    )

    monkeypatch.setattr(
        teste_login,
        "avaliar_login",
        lambda *args: (
            10,
            ["Indicador de sucesso identificado"],
            []
        )
    )

    monkeypatch.setattr(
        teste_login,
        "classificar_login",
        lambda pontos: "SUCESSO PROVÁVEL"
    )

    relatorios = []

    monkeypatch.setattr(
        teste_login,
        "gerar_relatorio",
        lambda dados: relatorios.append(dados)
    )

    monkeypatch.setattr(
        teste_login,
        "perf_counter",
        iter([10.0, 10.15, 11.0]).__next__
    )

    teste_login.preencher_formulario(
        resultado,
        "aluno",
        "senha",
        botao_locator,
        PaginaFake(),
        {"preparacao": 0.4, "deteccao": 0.05},
        9.0,
        "Detecção híbrida"
    )

    assert len(relatorios) == 1
    assert relatorios[0]["resultado"] == "SUCESSO PROVÁVEL"