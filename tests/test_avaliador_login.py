import pytest
from avaliador_login import procurar_palavras, avaliar_login, classificar_login


class LocatorVisibilidadeFake:
    def __init__(self, visivel=True, erro=False):
        self.visivel = visivel
        self.erro = erro

    def is_visible(self):
        if self.erro:
            raise RuntimeError("locator indisponível")
        return self.visivel


def estado(elementos=10, texto="Login", altura=500, mensagens = None):
    return {"elementos": elementos, 
            "texto": texto, 
            "altura": altura,
            "mensagens": mensagens or []}


def avaliar(antes, depois, usuario=True, senha=True, botao=True,
            url_inicial="/login", url_final="/login"):
    return avaliar_login(
        None, antes, depois,
        LocatorVisibilidadeFake(usuario),
        LocatorVisibilidadeFake(senha),
        LocatorVisibilidadeFake(botao),
        0.2, "Locators conhecidos", url_inicial, url_final
    )


def test_procurar_palavras_ignora_maiusculas_e_minusculas():
    assert procurar_palavras("WELCOME! ocorreu ERRO", ["welcome", "erro", "invalid"]) == ["welcome", "erro"]


def test_procurar_palavras_retorna_lista_vazia_sem_correspondencia():
    assert procurar_palavras("Página inicial", ["erro", "invalid"]) == []


@pytest.mark.parametrize(
    ("pontos", "esperado"),
    [
        (5, "SUCESSO PROVÁVEL"), (20, "SUCESSO PROVÁVEL"),
        (-5, "FALHA PROVÁVEL"), (-20, "FALHA PROVÁVEL"),
        (4, "INCONCLUSIVO"), (-4, "INCONCLUSIVO"), (0, "INCONCLUSIVO"),
    ],
)
def test_classificar_login_nos_limites_de_pontuacao(pontos, esperado):
    assert classificar_login(pontos) == esperado


def test_avaliar_login_soma_evidencias_de_sucesso_e_mudancas():
    pontos, evidencias, fatores = avaliar(
        estado(10, "Formulário de acesso", 500),
        estado(20, "Welcome - Dashboard", 700),
        usuario=False, senha=False, botao=False,
        url_inicial="/login", url_final="/dashboard"
    )
    assert pontos == 18
    assert any("Indicadores de sucesso" in item for item in evidencias)
    assert any(fator["nome"] == "Mudança de URL" for fator in fatores)


def test_avaliar_login_desconta_quando_formulario_permanece_visivel():
    pontos, evidencias, fatores = avaliar(estado(), estado())
    assert pontos == -3
    assert "Formulário de login continua visível" in evidencias
    assert fatores[0]["pontos"] == -3


def test_avaliar_login_soma_quando_formulario_desaparece():
    pontos, evidencias, fatores = avaliar(estado(), estado(), False, False, False)
    assert pontos == 3
    assert "Formulário de login não está mais visível" in evidencias
    assert fatores[0]["pontos"] == 3


def test_avaliar_login_identifica_indicadores_de_erro():
    mensagens_depois = [
        {
            "seletor": '[id*="error" i]',
            "id": "error",
            "classe": "show",
            "texto": "Invalid password"
        }
    ]
    pontos, evidencias, fatores = avaliar(
        estado(texto="Login"), 
        estado(
            texto="Invalid password",
            mensagens = mensagens_depois
            ),
    )
    assert pontos == -12  # -10 erro, -3 formulário visível, +1 texto alterado
    assert any("Indicadores de erro" in item for item in evidencias)
    assert fatores[0]["pontos"] == -10


def test_avaliar_login_trata_excecao_ao_verificar_formulario():
    
    antes = estado()
    depois = estado()
    pontos, evidencias, fatores = avaliar_login(
        None, antes, depois,
        LocatorVisibilidadeFake(erro=True), LocatorVisibilidadeFake(), LocatorVisibilidadeFake(),
        0.2, "Estrutura", "/login", "/login"
    )
    assert pontos == 2
    assert any("não estão mais disponíveis" in item for item in evidencias)


def test_avaliar_login_nao_registra_mudanca_de_url_quando_url_e_igual():
    pontos, evidencias, fatores = avaliar(estado(), estado())
    assert not any(fator["nome"] == "Mudança de URL" for fator in fatores)
    assert "URL permaneceu a mesma" in evidencias


def test_avaliar_login_registra_mudanca_de_url():
    pontos, evidencias, fatores = avaliar(estado(), estado(), url_final="/inicio")
    assert any(fator["nome"] == "Mudança de URL" and fator["pontos"] == 2 for fator in fatores)
    assert any("URL mudou" in item for item in evidencias)
