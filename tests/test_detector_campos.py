import pytest

import detector_campos
from detector_campos import (
    detectar_elemento,
    detectar_por_estrutura,
    analisador_formulario_autenticacao,
    eh_botao_login,
)
from conftest import LocatorFake


def campo(locator, origem):
    return {"locator": locator, "origem": origem}


class FormFake:
    def __init__(self, inputs=None, botoes=None):
        self.inputs = inputs or []
        self.botoes = botoes or []

    def locator(self, seletor):
        if seletor == "input":
            return ListaFake(self.inputs)
        if seletor == "button, input[type='submit'], input[type='button']":
            return ListaFake(self.botoes)
        if seletor in ("button", "input[type='submit']", "input[type='button']", "[role='button']"):
            return ListaFake([])
        raise AssertionError(f"Seletor não esperado: {seletor}")


class ListaFake:
    def __init__(self, itens):
        self.itens = itens

    def count(self):
        return len(self.itens)

    def nth(self, indice):
        return self.itens[indice]


class PageEstruturalFake:
    def __init__(self, form):
        self.form = form

    def locator(self, seletor):
        assert seletor == "form"
        return ObjetoFirstFake(self.form)


class ObjetoFirstFake:
    def __init__(self, objeto):
        self.first = objeto


def test_detectar_elemento_retorna_locator_unico_e_visivel():
    locator = LocatorFake()
    encontrado, origem = detectar_elemento([(locator, "ID - email")])
    assert encontrado is locator
    assert origem == "ID - email"


@pytest.mark.parametrize("quantidade", [0, 2, 3])
def test_detectar_elemento_ignora_quantidade_diferente_de_um(quantidade):
    locator = LocatorFake(quantidade=quantidade)
    assert detectar_elemento([(locator, "CSS")]) == (None, None)


def test_detectar_elemento_continua_quando_locator_lanca_excecao():
    com_erro = LocatorFake(error=True)
    valido = LocatorFake()
    assert detectar_elemento([(com_erro, "primeiro"), (valido, "segundo")]) == (valido, "segundo")


def test_detectar_elemento_continua_quando_elemento_nao_fica_visivel():
    invisivel = LocatorFake(visible=False)
    valido = LocatorFake()
    assert detectar_elemento([(invisivel, "primeiro"), (valido, "segundo")]) == (valido, "segundo")


def test_analisador_nao_chama_estrutura_quando_todos_locators_sao_encontrados(monkeypatch):
    usuario, senha, botao = LocatorFake(), LocatorFake(), LocatorFake()
    monkeypatch.setattr(detector_campos, "encontrar_campo_email", lambda page: (usuario, "Label - Email"))
    monkeypatch.setattr(detector_campos, "encontrar_campo_senha", lambda page: (senha, "Label - Senha"))
    monkeypatch.setattr(detector_campos, "encontrar_botao_login", lambda page: (botao, "Role button - Entrar"))

    def nao_deveria_chamar(page):
        pytest.fail("A análise estrutural não deveria ser executada")

    monkeypatch.setattr(detector_campos, "detectar_por_estrutura", nao_deveria_chamar)
    resultado = analisador_formulario_autenticacao(page=None)

    assert resultado["usuario"] == campo(usuario, "Label - Email")
    assert resultado["senha"] == campo(senha, "Label - Senha")
    assert resultado["botao"] == campo(botao, "Role button - Entrar")
    assert resultado["metodo"] == "Locators conhecidos"


@pytest.mark.parametrize(
    ("conhecidos", "estruturais", "metodo_esperado", "origens_esperadas"),
    [
        ((True, True, False), (False, False, True), "Detecção híbrida",
         ("ID - email", "Placeholder - Senha", "Estrutura (button)")),
        ((False, True, True), (True, False, False), "Detecção híbrida",
         ("Estrutura", "Placeholder - Senha", "Role button - Login")),
        ((False, False, False), (True, True, True), "Análise estrutural",
         ("Estrutura", "Estrutura", "Estrutura (button)")),
        ((True, False, False), (False, False, False), "Locators conhecidos",
         ("ID - email", None, None)),
    ],
)
def test_analisador_combina_estrategias_sem_substituir_resultados(
    monkeypatch, conhecidos, estruturais, metodo_esperado, origens_esperadas
):
    nomes = ("usuario", "senha", "botao")
    locators_conhecidos = [LocatorFake() if achou else None for achou in conhecidos]
    locators_estruturais = [
        campo(LocatorFake(), origem) if achou else None
        for achou, origem in zip(estruturais, ("Estrutura", "Estrutura", "Estrutura (button)"))
    ]
    origens_conhecidas = ("ID - email", "Placeholder - Senha", "Role button - Login")

    monkeypatch.setattr(detector_campos, "encontrar_campo_email",
                        lambda page: (locators_conhecidos[0], origens_conhecidas[0]))
    monkeypatch.setattr(detector_campos, "encontrar_campo_senha",
                        lambda page: (locators_conhecidos[1], origens_conhecidas[1]))
    monkeypatch.setattr(detector_campos, "encontrar_botao_login",
                        lambda page: (locators_conhecidos[2], origens_conhecidas[2]))
    monkeypatch.setattr(detector_campos, "detectar_por_estrutura",
                        lambda page: dict(zip(nomes, locators_estruturais), metodo="Análise estrutural"))

    resultado = analisador_formulario_autenticacao(page=None)

    assert resultado["metodo"] == metodo_esperado
    for nome, origem in zip(nomes, origens_esperadas):
        if origem is None:
            assert resultado[nome] is None
        else:
            assert resultado[nome]["origem"] == origem

    # Quando a estratégia conhecida encontrou o campo, o locator original é preservado.
    for indice, nome in enumerate(nomes):
        if conhecidos[indice]:
            assert resultado[nome]["locator"] is locators_conhecidos[indice]


def test_analisador_retorna_metodo_sem_identificacao_quando_nada_e_encontrado(monkeypatch):
    monkeypatch.setattr(detector_campos, "encontrar_campo_email", lambda page: (None, None))
    monkeypatch.setattr(detector_campos, "encontrar_campo_senha", lambda page: (None, None))
    monkeypatch.setattr(detector_campos, "encontrar_botao_login", lambda page: (None, None))
    monkeypatch.setattr(detector_campos, "detectar_por_estrutura", lambda page: {
        "usuario": None, "senha": None, "botao": None, "metodo": "Análise estrutural"
    })

    resultado = analisador_formulario_autenticacao(None)
    assert resultado["usuario"] is None
    assert resultado["senha"] is None
    assert resultado["botao"] is None
    assert resultado["metodo"] == "Nenhuma estratégia identificou elementos"


def test_detectar_por_estrutura_identifica_usuario_senha_e_botao():
    usuario = LocatorFake(atributos={"type": "text", "name": "username"})
    senha = LocatorFake(atributos={"type": "password", "name": "credential"})
    botao = LocatorFake(texto="Acessar", atributos={"type": "submit"})
    form = FormFake(inputs=[usuario, senha], botoes=[botao])

    resultado = detectar_por_estrutura(PageEstruturalFake(form))

    assert resultado["usuario"]["locator"] is usuario
    assert resultado["senha"]["locator"] is senha
    assert resultado["botao"]["locator"] is botao
    assert resultado["usuario"]["origem"] == "Estrutura"
    assert resultado["botao"]["origem"] == "Estrutura (button)"


def test_detectar_por_estrutura_ignora_botao_de_mostrar_senha():
    usuario = LocatorFake(atributos={"name": "email"})
    senha = LocatorFake(atributos={"type": "password"})
    mostrar_senha = LocatorFake(texto="Mostrar senha", atributos={"type": "button"})
    entrar = LocatorFake(texto="Entrar", atributos={"type": "submit"})
    form = FormFake(inputs=[usuario, senha], botoes=[mostrar_senha, entrar])

    resultado = detectar_por_estrutura(PageEstruturalFake(form))
    assert resultado["botao"]["locator"] is entrar


def test_detectar_por_estrutura_retorna_none_quando_formulario_nao_tem_campos_reconheciveis():
    campo_sem_identificacao = LocatorFake(atributos={"type": "text", "name": "campo1"})
    botao_sem_identificacao = LocatorFake(texto="Enviar", atributos={"type": "submit"})
    form = FormFake(inputs=[campo_sem_identificacao], botoes=[botao_sem_identificacao])

    resultado = detectar_por_estrutura(PageEstruturalFake(form))
    assert resultado["usuario"] is None
    assert resultado["senha"] is None
    assert resultado["botao"] is None


def test_rejeita_botao_mostrar_senha():
    botao = LocatorFake(
        texto="",
        atributos={
            "type": "button",
            "aria-label": "Mostrar senha",
            "class": "eye-icon"
        }
    )

    assert eh_botao_login(botao) is False


def test_rejeita_botao_ocultar_senha():
    botao = LocatorFake(
        texto="",
        atributos={
            "type": "button",
            "aria-label": "Ocultar senha"
        }
    )

    assert eh_botao_login(botao) is False


def test_rejeita_botao_com_classe_password_toggle():
    botao = LocatorFake(
        texto="",
        atributos={
            "type": "button",
            "class": "password-toggle"
        }
    )

    assert eh_botao_login(botao) is False


def test_identifica_botao_acessar():
    botao = LocatorFake(
        texto="Acessar",
        atributos={"type": "button"}
    )

    assert eh_botao_login(botao) is True


def test_rejeita_submit_com_rotulo_generico():
    botao = LocatorFake(
        texto="Enviar",
        atributos={"type": "submit"}
    )

    assert eh_botao_login(botao) is False


def test_identifica_botao_submit():
    botao = LocatorFake(
        texto="",
        atributos={"type": "submit"}
    )

    assert eh_botao_login(botao) is True


def test_nao_identifica_botao_com_apenas_classe_login():
    botao = LocatorFake(
        texto="",
        atributos={
            "type": "button",
            "class": "login-container"
        }
    )

    assert eh_botao_login(botao) is False
