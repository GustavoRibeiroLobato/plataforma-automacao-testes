from palavras_chave import PALAVRAS
from time import sleep


def detectar_elemento(lista_locator:list):
    for locator, nome_locator in lista_locator:
        try:
            if locator.count() == 1:

                locator.first.wait_for(state="visible", timeout = 500)
                return locator.first, nome_locator
            
        except Exception:
            continue
    return None, None


def encontrar_campo_email(page):

    locators = [
        (page.get_by_label("Username"), "Label - Username"),
        (page.get_by_placeholder("Username"), "Placeholder - Username"),
        (page.locator("#username"), "ID - #username"),
        (page.locator("[name='username']"), "Atributo name = 'username'"),
        (page.get_by_label("Email"), "Label - Email"),
        (page.get_by_placeholder("Email"), "Placeholder - Email"),
        (page.locator("#email"), "ID - #email"),
        (page.locator("[name='email']"), "Atributo name = 'email'" ),
        (page.locator("input[type='email']"), "Tipo do input - email"),
        (page.locator("input[placeholder*='email' i]"),"Placeholder CSS parcial (case-insensitive)"),
        
    ]
    
    return detectar_elemento(locators)

def encontrar_campo_senha(page):
    locators = [
        (page.get_by_label("Senha"), "Label - Senha"),
        (page.get_by_label("Password"), "Label - Password"),
        (page.get_by_placeholder("Senha"), "Placeholder - Senha"),
        (page.get_by_placeholder("Password"), "Placeholder - Password"),
        (page.locator("#password"), "ID - #password"),
        (page.locator("#senha"), "ID - #senha"),
        (page.locator("input[type='password']"), "Tipo do input - password")
    ]
    return detectar_elemento(locators)


def eh_botao_login(botao):
    texto = (botao.inner_text() or "").lower()

    aria = (botao.get_attribute("aria-label") or "").lower()
    title = (botao.get_attribute("title") or "").lower()

    identificador = (botao.get_attribute("id") or "").lower()
    classe = (botao.get_attribute("class") or "").lower()
    tipo = (botao.get_attribute("type") or "").lower()
    value = (botao.get_attribute("value") or "").lower()
    name = (botao.get_attribute("name") or "").lower()


    # Todas as informações disponíveis para exclusão.
    metadados = (
        f"{texto} {aria} {title} {identificador} "
        f"{classe} {tipo} {value} {name}"
    )

    # 1. Rejeita controles auxiliares.
    if any(
        palavra in metadados
        for palavra in PALAVRAS["IGNORAR_BOTOES"]
    ):
        return False

    # 2. Verifica informações que identificam a ação.
    rotulo = f"{texto} {aria} {title} {value}".strip()

    identificadores_login = f"{identificador} {name}"

    if any(palavra in rotulo for palavra in PALAVRAS["botao"]):
        return True

    if any(
        palavra in identificadores_login
        for palavra in ("login", "signin", "submit", "acessar")
    ):
        return True

    print("DEBUG texto:", repr(texto))
    print("DEBUG aria:", repr(aria))
    print("DEBUG title:", repr(title))
    print("DEBUG value:", repr(value))
    print("DEBUG rotulo:", repr(rotulo))
    print("DEBUG tipo:", repr(tipo))

    #3. Se existe um rótulo, mas ele não indica login,
    # não considera o botão como botão de autenticação.
    if rotulo:
        return False
    
    # 4. Submit sem rótulo pode ser aceito como evidência
    # estrutural, desde que não tenha sido rejeitado antes.
    if tipo == "submit":
        return True

    return False



def encontrar_botao_login(page):

    locators = [
        (
            page.get_by_role("button", name="Acessar", exact=True),
            "Role button - Acessar"
        ),
        (
            page.get_by_role("button", name="Entrar", exact=True),
            "Role button - Entrar"
        ),
        (
            page.get_by_role("button", name="Login", exact=True),
            "Role button - Login"
        ),
        (
            page.get_by_role("button", name="Log In", exact=True),
            "Role button - Log In"
        ),
        (
            page.get_by_role("button", name="Submit", exact=True),
            "Role button - Submit"
        ),
        (
            page.locator("#submit"),
            "ID - #submit"
        ),
        (
            page.locator("button[type='submit']"),
            "CSS - Button submit"
        ),
        (
            page.locator("input[type='submit']"),
            "CSS - Input submit"
        ),
        (
            page.locator("#login-button"),
            "ID - #login-button"
        ),
    ]

    for locator, origem in locators:
        try:
            if locator.count() != 1:
                continue

            candidato = locator.first

            candidato.wait_for(
                state="visible",
                timeout=500
            )

            if eh_botao_login(candidato):
                return candidato, origem

        except Exception:
            continue

    return None, None



def detectar_por_estrutura(page):

    resultado = {
        "usuario": None,
        "senha": None,
        "botao": None,
        "metodo": "Análise estrutural"
    }
    
    form = page.locator("form").first
    inputs = form.locator("input")

    for i in range(inputs.count()):

        campo = inputs.nth(i)

        tipo = (campo.get_attribute("type") or "").lower()
        nome = (campo.get_attribute("name") or "").lower()
        placeholder = (campo.get_attribute("placeholder") or "").lower()
        identificador = (campo.get_attribute("id") or "").lower()

        texto = f"{tipo} {nome} {placeholder} {identificador}"


        if resultado["usuario"] is None:
            if any(p in texto for p in PALAVRAS["usuario"]):
                resultado["usuario"] = {
                    "locator": campo,
                    "origem": "Estrutura"
                }

        if resultado["senha"] is None:
            if any(p in texto for p in PALAVRAS["senha"]):
                resultado["senha"] = {
                    "locator": campo,
                    "origem": "Estrutura"
                }

        #if resultado["botao"] is None:
         #   if "login" in texto or "entrar" in texto:
          #      resultado["botao"] = {
           #         "locator": campo,
            #        "origem": "Estrutura"
             #   }

    buttons = form.locator("button, input[type='submit'], input[type='button']")

    for i in range(buttons.count()):

        botao = buttons.nth(i)

        try:
            if not botao.is_visible():
                continue

            if eh_botao_login(botao):

                resultado["botao"] = {
                    "locator": botao,
                    "origem": "Estrutura (button)"
                }

                break

        except Exception:
            continue

    print("Quantidade de botões:", buttons.count())
    print("Buttons:", form.locator("button").count())
    print("Submit:", form.locator("input[type='submit']").count())
    print("Input Button:", form.locator("input[type='button']").count())
    print("Role Button:", form.locator("[role='button']").count())
    return resultado


def analisador_formulario_autenticacao(page):

    resultado = {
        "usuario": None,
        "senha": None,
        "botao": None,
        "metodo": None
    }

    # Primeira tentativa
    usuario, nome_usuario = encontrar_campo_email(page)
    senha, nome_senha = encontrar_campo_senha(page)
    botao, nome_botao = encontrar_botao_login(page)

    if usuario is not None:
        resultado["usuario"] = {
            "locator": usuario,
            "origem": nome_usuario
        }

    if senha is not None:
        resultado["senha"] = {
            "locator": senha,
            "origem": nome_senha
        }

    if botao is not None:
        resultado["botao"] = {
            "locator": botao,
            "origem": nome_botao
        }

    # SEGUNDA ESTRATÉGIA: ANÁLISE ESTRUTURAL
    # Executada somente quando algum elemento estiver faltando.

    campos = ("usuario", "senha", "botao")
    if any(resultado[campo] is None for campo in campos):

        estrutural = detectar_por_estrutura(page)

        for campo in campos:

            # Só utiliza o resultado estrutural
            # quando o elemento ainda não foi encontrado.

            if resultado[campo] is None and estrutural.get(campo) is not None:
                resultado[campo] = estrutural[campo]

    # IDENTIFICA AS ESTRATÉGIAS UTILIZADAS

    origens = [
        resultado[campo]["origem"]
        for campo in campos
        if resultado[campo] is not None
    ]

    utilizou_estrutura = any(
        origem.startswith("Estrutura")
        for origem in origens
    )

    utilizou_conhecidos = any(
        not origem.startswith("Estrutura")
        for origem in origens
    )

    if utilizou_estrutura and utilizou_conhecidos:
        resultado["metodo"] = "Detecção híbrida"

    elif utilizou_estrutura:
        resultado["metodo"] = "Análise estrutural"

    elif utilizou_conhecidos:
        resultado["metodo"] = "Locators conhecidos"

    else:
        resultado["metodo"] = "Nenhuma estratégia identificou elementos"

    return resultado

