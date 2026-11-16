import pytest


class LocatorFake:
    """Representa um locator do Playwright nos testes unitários."""

    def __init__(self, visible=True, error=False, quantidade=1, atributos=None,
                 texto="", filhos=None):
        self.visible = visible
        self.error = error
        self.quantidade = quantidade
        self.atributos = atributos or {}
        self.texto = texto
        self.filhos = filhos or {}
        self.first = self

    def count(self):
        if self.error:
            raise RuntimeError("falha simulada ao contar elementos")
        return self.quantidade

    def wait_for(self, state="visible", timeout=500):
        if self.error or not self.visible:
            raise RuntimeError("elemento não ficou visível")

    def is_visible(self):
        if self.error:
            raise RuntimeError("elemento indisponível")
        return self.visible

    def get_attribute(self, nome):
        return self.atributos.get(nome)

    def inner_text(self):
        return self.texto

    def nth(self, indice):
        return self.filhos[indice]

    def locator(self, seletor):
        return self.filhos[seletor]


@pytest.fixture
def locator_fake():
    return LocatorFake
