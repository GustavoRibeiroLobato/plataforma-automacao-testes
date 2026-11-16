import estabilizador_pagina
from estabilizador_pagina import coletar_estado, esperar_pagina_estavel


class LocatorCountFake:
    def __init__(self, quantidade=8):
        self.quantidade = quantidade

    def count(self):
        return self.quantidade


class PageFake:
    def __init__(self, texto="Página de login", altura=600, elementos=8, erro=False):
        self.texto = texto
        self.altura = altura
        self.elementos = elementos
        self.erro = erro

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

        seletores_mensagens = [
            '[role="alert"]',
            '[aria-live]',
            '[id*="error" i]',
            '[class*="error" i]',
            '.alert',
            '.invalid'
        ]

        assert seletor in seletores_mensagens

        return LocatorCountFake(0)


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
