import pytest
from avaliador_login import procurar_palavras, avaliar_login, classificar_login
from palavras_chave import PALAVRAS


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

    mensagens_depois = [
        {
            "seletor": '[role="alert"]',
            "indice": 0,
            "id": "success",
            "classe": "show",
            "texto": "Welcome to your Dashboard"
        }
    ]

    pontos, evidencias, fatores = avaliar(
        estado(10, "Formulário de acesso", 500),
        estado(
            20,
            "Welcome - Dashboard",
            700,
            mensagens=mensagens_depois
        ),
        usuario=False,
        senha=False,
        botao=False,
        url_inicial="/login",
        url_final="/dashboard"
    )

    assert pontos == 16

    assert any(
        "Indicadores de sucesso" in item
        for item in evidencias
    )

    fator_sucesso = next(
        fator for fator in fatores
        if fator["nome"] == "Indicadores de sucesso"
    )

    assert fator_sucesso["mensagens"][0]["situacao"] == "NOVA"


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



@pytest.mark.parametrize(
    ("usuario", "senha", "botao"),
    [
        (True, True, False),
        (True, False, True),
        (False, True, True),
        (True, False, False),
        (False, True, False),
        (False, False, True),
    ],
)
def test_avaliar_login_nao_pontua_quando_formulario_desaparece_parcialmente(usuario, senha, botao):
    
    pontos, evidencias, fatores = avaliar(
        estado(),
        estado(),
        usuario=usuario,
        senha=senha,
        botao=botao
    )

    assert pontos == 0

    assert any(
        fator["nome"] == "Formulário parcialmente visível"
        and fator["pontos"] == 0
        for fator in fatores
    )

    assert (
        "Apenas parte dos elementos do formulário desapareceu"
        in evidencias
    )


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


def test_avaliar_login_registra_mudanca_de_url_sem_pontuar():
    pontos_com_mudanca, evidencias, fatores = avaliar(
        estado(),
        estado(),
        url_final="/inicio"
    )

    pontos_sem_mudanca, _, _ = avaliar(
        estado(),
        estado()
    )

    fator_url = next(
        fator for fator in fatores
        if fator["nome"] == "Mudança de URL"
    )

    assert fator_url["pontos"] == 0
    assert pontos_com_mudanca == pontos_sem_mudanca
    assert "URL mudou de /login para /inicio" in evidencias


def test_avaliar_login_prioriza_erro_explicito_sobre_indicadores_de_sucesso():

    mensagens_depois = [
        {
            "seletor": '[class*="error" i]',
            "id": None,
            "classe": "error",
            "texto": "The username and password could not be verified."
        }
    ]

    pontos, evidencias, fatores = avaliar(
        estado(
            elementos=110,
            texto="Customer Login"
        ),
        estado(
            elementos=80,
            texto="Dashboard Products Error!",
            altura=588,
            mensagens=mensagens_depois
        ),
        usuario=True,
        senha=True,
        botao=True,
        url_inicial="/index.htm",
        url_final="/login.htm"
    )

    assert pontos <= -5

    assert classificar_login(pontos) == "FALHA PROVÁVEL"

    assert any(
        "Indicadores de erro" in item
        for item in evidencias
    )

    assert any(
        "Regra de prioridade aplicada" in item
        for item in evidencias
    )


def test_palavra_products_nao_e_indicador_de_sucesso():

    assert procurar_palavras(
        "Products",
        PALAVRAS["sucesso"]
    ) == []

def test_avaliar_login_ignora_mensagem_de_erro_preexistente():

    mensagem_antes = {
        "seletor": '[id*="error" i]',
        "indice": 0,
        "id": "error",
        "classe": "",
        "texto": "Your username is invalid!"
    }

    mensagem_depois = mensagem_antes.copy()

    pontos, evidencias, fatores = avaliar(
        estado(mensagens=[mensagem_antes]),
        estado(mensagens=[mensagem_depois])
    )

    assert not any(
        fator["nome"] == "Indicadores de erro"
        for fator in fatores
    )

    assert pontos == -3


def test_avaliar_login_identifica_mensagem_com_classe_alterada():

    mensagem_antes = {
        "seletor": '[id*="error" i]',
        "indice": 0,
        "id": "error",
        "classe": "",
        "texto": "Your username is invalid!"
    }

    mensagem_depois = {
        "seletor": '[id*="error" i]',
        "indice": 0,
        "id": "error",
        "classe": "show",
        "texto": "Your username is invalid!"
    }

    pontos, evidencias, fatores = avaliar(
        estado(mensagens=[mensagem_antes]),
        estado(mensagens=[mensagem_depois])
    )

    fator_erro = next(
        fator for fator in fatores
        if fator["nome"] == "Indicadores de erro"
    )

    assert pontos <= -5
    assert fator_erro["mensagens"][0]["situacao"] == "ALTERADA"