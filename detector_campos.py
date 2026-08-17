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

def encontrar_botao_login(page):
    locators = [
        (page.locator("div[role='none'] >> text=Entrar"), "Texto 'Entrar' dentro de Div estrutural (role='none')"),
        (page.get_by_text("Log in", exact=True), "Texto exato - Log in"),
        (page.get_by_role("button", name="Entrar"), "Role button - Entrar"),
        (page.get_by_role("button", name="Login"), "Role button - Login"),
        (page.get_by_role("button", name="Log In"), "Role button - Log In"),
        (page.locator("button[type='submit']"), "Selector CSS submit"),
        (page.locator("#login-button"), "ID - #login-button"),
        (page.locator("form button"), "Tag button dentro da tag form"),
        (page.get_by_text("Entrar", exact=True), "Texto exato - Entrar")
    ]
    return detectar_elemento(locators)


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

        texto = (
            botao.inner_text() or ""
        ).lower()

        aria = (
            botao.get_attribute("aria-label") or ""
        ).lower()

        identificador = (
            botao.get_attribute("id") or ""
        ).lower()

        tipo = (
            botao.get_attribute("type") or ""
        ).lower()
        
        value = (
            botao.get_attribute("value") or ""
            ).lower()

        name = (
            botao.get_attribute("name") or ""
            ).lower()

        class_name = (
            botao.get_attribute("class") or ""
            ).lower()


        descricao = f"{texto} {aria} {identificador} {tipo} {value} {name} {class_name}"

        print("=" * 50)
        print("Botão", i)
        print("Texto:", texto)
        print("Aria:", aria)
        print("ID:", identificador)
        print("Tipo:", tipo)
        print("Tudo:", descricao)
        
        
        if any(p in descricao for p in PALAVRAS["IGNORAR_BOTOES"]):
            continue

        if any(p in descricao for p in PALAVRAS["botao"]):
            resultado["botao"] = {
                "locator": botao,
                "origem": "Estrutura (button)"
            }
            break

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

    if usuario is not None and senha is not None:
        resultado["usuario"] = {
                                "locator": usuario,
                                "origem": nome_usuario
                                }
        resultado["senha"] =   {
                                "locator": senha,
                                "origem": nome_senha
                                }
        resultado["botao"] =   {
                                "locator": botao,
                                "origem": nome_botao
                                }
        resultado["metodo"] = "Locators conhecidos"

        return resultado

    # Segunda tentativa
    return detectar_por_estrutura(page)

