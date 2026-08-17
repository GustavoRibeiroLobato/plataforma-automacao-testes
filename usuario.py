from playwright.sync_api import sync_playwright
from teste_login import login


#Coleta os dados necessários para executar o teste
link = input("Link: ")
usuario = input("Usuario: ")
senha = input("Senha: ")

#Inicializa o Playwright e executa o teste de login
with sync_playwright() as pw:
        navegador = pw.chromium.launch(headless=False, slow_mo=1000, args=["--start-maximized"])
        pagina = navegador.new_page(no_viewport=True)

        #acessa a pagina informada pelo usuário
        pagina.goto(link, timeout=0)

        #aguarda o processo de carregamento da página
        pagina.wait_for_load_state("networkidle")

        # Executa o processo de detecção, preenchimento e avaliação do Login
        login(pagina, usuario, senha)

        