import estabilizador_pagina
from estabilizador_pagina import coletar_estado, esperar_pagina_estavel, coletar_mensagens_visiveis, aguardar_resultado_login


class ElementoFake:
    def __init__(self, texto="", id=None, classe=None, visivel=True, seletores=None):
        self.texto = texto
        self.id = id
        self.classe = classe
        self.visivel = visivel
        self.seletores = seletores or []

    def is_visible(self):
        return self.visivel

    def inner_text(self):
        return self.texto

    def get_attribute(self, atributo):
        if atributo == "id":
            return self.id
        if atributo == "class":
            return self.classe
        return None

    def evaluate(self, script, seletores):
        for seletor in seletores:
            if seletor in self.seletores:
                return seletor
        return None

    
class LocatorFake:
    def __init__(self, elementos=None):
        self.elementos = elementos or []

    def count(self):
        return len(self.elementos)

    def nth(self, indice):
        return self.elementos[indice]


class LocatorCountFake:
    def __init__(self, quantidade=8):
        self.quantidade = quantidade

    def count(self):
        return self.quantidade


class PageFake:
    def __init__(self, texto="Página de login", altura=600, elementos=8, erro=False, mensagens_por_seletor=None):
        self.texto = texto
        self.altura = altura
        self.elementos = elementos
        self.erro = erro
        self.mensagens_por_seletor = mensagens_por_seletor or {}

    def evaluate(self, script):
        if self.erro:
            raise RuntimeError("falha simulada no JavaScript")
        if "innerText" in script:
            return self.texto
        if "scrollHeight" in script:
            return self.altura
        raise AssertionError(f"Script inesperado: {script}")

    def locator(self, seletor):
        if seletor == "*":
            return LocatorCountFake(self.elementos)

        if seletor == ", ".join([
            '[role="alert"]',
            '[aria-live]',
            '[role="status"]',
            '[id*="error" i]',
            '[class*="error" i]',
            '.alert',
            '.invalid',
            'a, button, [role="button"]',
            'h1, h2, h3, h4, p'
        ]):
            elementos_unicos = []
            vistos = set()

            for lista in self.mensagens_por_seletor.values():
                for elemento in lista:
                    identificador = id(elemento)

                    if identificador not in vistos:
                        vistos.add(identificador)
                        elementos_unicos.append(elemento)

            return LocatorFake(elementos_unicos)

        raise AssertionError(f"Seletor inesperado: {seletor}")


def test_coletar_estado_retorna_todas_as_metricas():
    page = PageFake()

    assert coletar_estado(page) == {
        "elementos": 8,
        "altura": 600,
        "texto": "Página de login",
        "texto_tamanho": len("Página de login"),
        "mensagens": []
    }


def test_coletar_estado_propaga_erro_de_avaliacao():
    page = PageFake(erro=True)
    try:
        coletar_estado(page)
    except RuntimeError as erro:
        assert "JavaScript" in str(erro)
    else:
        raise AssertionError("Era esperado que a falha fosse propagada")


def test_esperar_pagina_estavel_retorna_true_apos_repeticoes(monkeypatch):
    monkeypatch.setattr(estabilizador_pagina, "coletar_estado", lambda page: {
        "elementos": 10, "altura": 500, "texto_tamanho": 20, "texto": "Login"
    })
    monkeypatch.setattr(estabilizador_pagina, "sleep", lambda intervalo: None)
    assert esperar_pagina_estavel(None, intervalo=0, estabilidade=2, timeout=1) is True


def test_esperar_pagina_estavel_retorna_false_quando_estado_muda_continuamente(monkeypatch):
    contador = {"valor": 0}

    def estado_variavel(page):
        contador["valor"] += 1
        return {
            "elementos": contador["valor"],
            "altura": 500,
            "texto_tamanho": 20,
            "texto": "Login"
        }

    monkeypatch.setattr(estabilizador_pagina, "coletar_estado", estado_variavel)
    monkeypatch.setattr(estabilizador_pagina, "sleep", lambda intervalo: None)
    assert esperar_pagina_estavel(None, intervalo=0, estabilidade=2, timeout=0.01) is False


def test_esperar_pagina_estavel_recupera_de_erro_temporario(monkeypatch):
    chamadas = {"valor": 0}

    def estado_com_erro_inicial(page):
        chamadas["valor"] += 1
        if chamadas["valor"] == 1:
            raise RuntimeError("DOM em navegação")
        return {
            "elementos": 10, "altura": 500,
            "texto_tamanho": 20, "texto": "Login"
        }

    monkeypatch.setattr(estabilizador_pagina, "coletar_estado", estado_com_erro_inicial)
    monkeypatch.setattr(estabilizador_pagina, "sleep", lambda intervalo: None)
    assert esperar_pagina_estavel(None, intervalo=0, estabilidade=1, timeout=1) is True


def test_coletar_mensagens_identifica_um_indicador_de_sucesso():
    page = PageFake(
        mensagens_por_seletor={
            'h1, h2, h3, h4, p': [
                ElementoFake("Bem-vindo!", id="welcome", seletores=['h1, h2, h3, h4, p'])
            ]
        }
    )

    mensagens = coletar_mensagens_visiveis(page)

    assert len(mensagens) == 1
    assert mensagens[0]["texto"] == "Bem-vindo!"
    assert mensagens[0]["id"] == "welcome"


def test_coletar_mensagens_identifica_multiplos_indicadores_de_sucesso():
    page = PageFake(
        mensagens_por_seletor={
            'a, button, [role="button"]': [
                ElementoFake("Log out", id="logout", seletores=['a, button, [role="button"]']),
            ],
            'h1, h2, h3, h4, p': [
                ElementoFake("Bem-vindo!", id="welcome", seletores=['h1, h2, h3, h4, p']),
                ElementoFake("Dashboard", id="dashboard", seletores=['h1, h2, h3, h4, p'])
            ]
        }
    )

    mensagens = coletar_mensagens_visiveis(page)

    textos = [mensagem["texto"] for mensagem in mensagens]

    assert len(mensagens) == 3
    assert "Bem-vindo!" in textos
    assert "Dashboard" in textos
    assert "Log out" in textos


def test_coletar_mensagens_ignora_elementos_sem_indicadores_de_sucesso():
    page = PageFake(
        mensagens_por_seletor={
            'a, button, [role="button"]': [
                ElementoFake("Continuar", id="continue", seletores=['a, button, [role="button"]']),
                ElementoFake("Esqueci minha senha", id="forgot", seletores=['a, button, [role="button"]'])
            ],
            'h1, h2, h3, h4, p': [
                ElementoFake("Página inicial", id="home", seletores=['h1, h2, h3, h4, p'])
            ]
        }
    )

    mensagens = coletar_mensagens_visiveis(page)

    assert mensagens == []


def test_coletar_mensagens_identifica_mensagem_de_erro():
    page = PageFake(
        mensagens_por_seletor={
            '[role="alert"]': [
                ElementoFake(
                    "Invalid username or password",
                    id="error-message",
                    classe="alert",
                    seletores=[
                        '[role="alert"]',
                        '[class*="error" i]',
                        '.alert'
                    ]
                )
            ]
        }
    )

    mensagens = coletar_mensagens_visiveis(page)

    assert len(mensagens) == 1
    assert mensagens[0]["texto"] == "Invalid username or password"
    assert mensagens[0]["id"] == "error-message"


def test_coletar_mensagens_ignora_elementos_invisiveis():
    page = PageFake(
        mensagens_por_seletor={
            'h1, h2, h3, h4, p': [
                ElementoFake(
                    "Bem-vindo!",
                    id="welcome",
                    visivel=False,
                    seletores=['h1, h2, h3, h4, p']
                )
            ]
        }
    )

    mensagens = coletar_mensagens_visiveis(page)

    assert mensagens == []


def test_aguardar_resultado_login_identifica_sucesso(monkeypatch):
    mensagens = [
        {
            "texto": "Logout"
        }
    ]

    monkeypatch.setattr(
        estabilizador_pagina,
        "coletar_mensagens_visiveis",
        lambda page: mensagens
    )

    resultado = aguardar_resultado_login(None)

    assert resultado == "sucesso"


def test_aguardar_resultado_login_identifica_erro(monkeypatch):
    mensagens = [
        {
            "texto": "Your email or password is incorrect!"
        }
    ]

    monkeypatch.setattr(
        estabilizador_pagina,
        "coletar_mensagens_visiveis",
        lambda page: mensagens
    )

    resultado = aguardar_resultado_login(None)

    assert resultado == "erro"


def test_aguardar_resultado_login_retorna_none_sem_evidencias(monkeypatch):
    monkeypatch.setattr(
        estabilizador_pagina,
        "coletar_mensagens_visiveis",
        lambda page: []
    )

    monkeypatch.setattr(
        estabilizador_pagina,
        "sleep",
        lambda intervalo: None
    )

    resultado = aguardar_resultado_login(
        None,
        timeout=0.01
    )

    assert resultado is None


def test_aguardar_resultado_login_prioriza_erro(monkeypatch):
    mensagens = [
        {"texto": "Logout"},
        {"texto": "Your email or password is incorrect!"}
    ]

    monkeypatch.setattr(
        estabilizador_pagina,
        "coletar_mensagens_visiveis",
        lambda page: mensagens
    )

    resultado = aguardar_resultado_login(None)

    assert resultado == "erro"



def test_aguardar_resultado_login_ignora_sucesso_preexistente_inalterado(monkeypatch):
    mensagem = {
        "seletor": 'h1, h2, h3, h4, p',
        "indice": 0,
        "id": "welcome",
        "classe": "mensagem",
        "texto": "Bem-vindo ao sistema!"
    }

    monkeypatch.setattr(
        estabilizador_pagina,
        "coletar_mensagens_visiveis",
        lambda page: [mensagem]
    )

    monkeypatch.setattr(
        estabilizador_pagina,
        "sleep",
        lambda intervalo: None
    )

    resultado = aguardar_resultado_login(
        None,
        mensagens_antes=[mensagem],
        timeout=0.001
    )

    assert resultado is None


def test_aguardar_resultado_login_identifica_erro_com_texto_alterado(monkeypatch):
    mensagem_antes = {
        "seletor": '[role="alert"]',
        "indice": 0,
        "id": "error-message",
        "classe": "alert",
        "texto": "Informe suas credenciais."
    }

    mensagem_depois = {
        "seletor": '[role="alert"]',
        "indice": 0,
        "id": "error-message",
        "classe": "alert",
        "texto": "Invalid username or password!"
    }

    monkeypatch.setattr(
        estabilizador_pagina,
        "coletar_mensagens_visiveis",
        lambda page: [mensagem_depois]
    )

    resultado = aguardar_resultado_login(
        None,
        mensagens_antes=[mensagem_antes]
    )

    assert resultado == "erro"


def test_aguardar_resultado_login_identifica_novo_indicador_de_sucesso(monkeypatch):
    mensagem_nova = {
        "seletor": 'a, button, [role="button"]',
        "indice": 0,
        "id": "logout",
        "classe": "btn",
        "texto": "Logout"
    }

    monkeypatch.setattr(
        estabilizador_pagina,
        "coletar_mensagens_visiveis",
        lambda page: [mensagem_nova]
    )

    resultado = aguardar_resultado_login(
        None,
        mensagens_antes=[]
    )

    assert resultado == "sucesso"



def test_coletar_mensagens_nao_duplica_elemento_com_multiplos_seletores():
    mensagem = ElementoFake(
        "Invalid username or password",
        id="error-message",
        classe="alert error",
        seletores=[
            '[role="alert"]',
            '[class*="error" i]',
            '.alert'
        ]
    )

    page = PageFake(
        mensagens_por_seletor={
            '[role="alert"]': [mensagem],
            '[class*="error" i]': [mensagem],
            '.alert': [mensagem]
        }
    )

    mensagens = coletar_mensagens_visiveis(page)

    assert len(mensagens) == 1
    assert mensagens[0]["texto"] == "Invalid username or password"
