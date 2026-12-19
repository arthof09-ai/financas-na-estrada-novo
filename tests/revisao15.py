"""Revisão 15 · a entrada do aplicativo (repaginada, Google e Apple).

Corre o cliente no endereço oficial, simulado no Chromium: o Supabase é
falso e nenhuma requisição sai do navegador. Confere os botões, os
provedores chamados, o erro, a Apple escondida até o provedor estar ligado,
a falta de internet, a CSP, a largura e gera as capturas da tela nova.
"""
from pathlib import Path
from subprocess import check_output
from urllib.parse import urlsplit
from shutil import which
from playwright.sync_api import sync_playwright
import json, sys

MIN = "--min" in sys.argv
CAPTURAS = "--capturas" in sys.argv
ORIGEM = "https://arthof09-ai.github.io/financas-na-estrada/"
AUTH = "https://jlnsyyvrnnqwafrsyyob.supabase.co/auth/v1/settings"
DEMO = "http://localhost:4029/"
SDK_FALSO = """
window.__oauth=[]; window.__falha=false;
window.supabase={createClient:()=>({
  auth:{
    getSession:async()=>({data:{session:null}}),
    onAuthStateChange(){},
    async signInWithOAuth(o){
      window.__oauth.push({provider:o.provider,redirectTo:o.options&&o.options.redirectTo});
      if(window.__falha==='lança') throw new Error('rede');
      return {error: window.__falha ? {message:'falhou'} : null};
    }
  },
  from(){throw new Error('sem sessão não se lê nada')}
})};
"""


def fontes():
    return check_output(["node", "--input-type=module", "-e",
                         "import {fontes} from './fontes.mjs';process.stdout.write(fontes())"])


def abrir(browser, apple=None, sdk=True, largura=390, altura=844, movel=True, base=ORIGEM):
    """apple: True/False responde o Auth; None = Auth inacessível."""
    p = browser.new_page(viewport={"width": largura, "height": altura}, service_workers="block",
                         is_mobile=movel, has_touch=movel, locale="pt-BR")
    p.set_default_timeout(5000)
    pedidos, erros = [], []
    p.on("pageerror", lambda e: erros.append(e.stack))

    def rota(r):
        u = r.request.url
        if u.startswith(AUTH):
            pedidos.append(r.request.headers.get("apikey", ""))
            if apple is None:
                return r.fulfill(status=503, body="indisponível")
            return r.fulfill(content_type="application/json", headers={"access-control-allow-origin": "*"},
                             body=json.dumps({"external": {"google": True, "apple": apple}, "disable_signup": False}))
        if not u.startswith(base):
            return r.abort()
        arq = Path(urlsplit(u[len(base):]).path or "index.html")
        if str(arq) == "assets/supabase.min.js":
            return r.fulfill(content_type="application/javascript", body=SDK_FALSO) if sdk else r.abort()
        if not MIN and str(arq) == "app.min.js":
            return r.fulfill(content_type="application/javascript", body=fontes())
        if not MIN and str(arq) == "app.min.css":
            return r.fulfill(path="app.css")
        if arq.is_file():
            return r.fulfill(path=arq)
        r.abort()

    p.route("**/*", rota)
    p.add_init_script("window.__csp=[];document.addEventListener('securitypolicyviolation',e=>window.__csp.push(e.violatedDirective+' '+e.blockedURI))")
    p.goto(base)
    return p, pedidos, erros


def sem_rolagem_lateral(p):
    return p.evaluate("document.querySelector('#telaLogin').scrollWidth<=innerWidth+1 && document.documentElement.scrollWidth<=innerWidth+1")


with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=which("chromium"))
    print("Revisão 15.1 ·", "minificado" if MIN else "fontes")

    # 1 · Provedor Apple ainda desligado: só o Google aparece.
    p, pedidos, erros = abrir(browser, apple=False)
    p.wait_for_selector("#telaLogin:not([hidden])")
    for _ in range(60):
        if pedidos: break
        p.wait_for_timeout(50)
    p.wait_for_timeout(300)
    ev = p.evaluate
    assert ev("REVISAO_APP===15.1")
    assert p.locator("#btnLoginGoogle").is_visible() and p.locator("#btnLoginGoogle").inner_text().strip() == "Entrar com Google"
    assert not p.locator("#btnLoginApple").is_visible()
    assert pedidos and all(k == ev("SUPABASE_ANON_KEY") for k in pedidos), "o Auth é consultado com a chave pública"
    assert ev("$('#loginRodapeApple').hidden")
    # A marca é a do cabeçalho: logo e "Estrada" em verde.
    assert ev("!!$('.login-caixa .brand img.logo') && getComputedStyle($('.login-caixa .brand em')).color") == "rgb(8, 117, 88)"
    assert "Estrada" == ev("$('.login-caixa .brand em').textContent")
    # O sentido do texto de privacidade e de gratuidade continua na porta.
    texto = ev("$('#telaLogin').innerText")
    for frase in ["Cada pessoa vê só os seus", "De graça", "Entrar com Google"]:
        assert frase in texto, frase
    # 15.1 · o convite vende três funções reais, nesta ordem.
    titulos = ev("$$('.login-promessas li b').map(b=>b.textContent)")
    assert titulos == ["A diária do dia, por fonte.", "Histórico e totais sempre à mão.", "Cartões sem susto."], titulos
    promessas = ev("$('.login-promessas').innerText")
    for termo in ["Uber", "99", "Semana, mês e ano", "recordes", "Fatura, limite e vencimento", "aviso antes de vencer"]:
        assert termo in promessas, termo
    for generica in ["Entre em segundos", "Não há nada para pagar"]:
        assert generica not in texto, generica
    # Cada função existe mesmo no aplicativo (não se vende o que não há).
    assert ev("['uber','f99'].every(f=>FONTES[f]) && 'recordes' in secoes && 'gastos' in secoes && typeof vencimentoCartao==='function' && typeof limitesNaCara==='function'")
    assert "Pluggy" not in texto
    # Google: chama o provedor certo com o retorno para o próprio aplicativo.
    p.locator("#btnLoginGoogle").tap()
    p.wait_for_function("() => (__oauth.length===1)")
    assert ev("__oauth[0]") == {"provider": "google", "redirectTo": ORIGEM}
    assert ev("$('#loginErro').textContent") == ""
    # Erro devolvido e erro lançado: a mesma mensagem aparece, e some ao tentar de novo.
    for falha in [True, "lança"]:
        ev(f"window.__falha={json.dumps(falha)}")
        p.locator("#btnLoginGoogle").tap()
        p.wait_for_function("() => ($('#loginErro').textContent.length>0)")
        assert ev("$('#loginErro').textContent") == "Não consegui abrir o login agora. Confira a internet e tente de novo."
        assert p.locator("#loginErro").is_visible()
        ev("window.__falha=false")
        p.locator("#btnLoginGoogle").tap()
        p.wait_for_function("() => ($('#loginErro').textContent==='')")
    assert ev("window.__csp") == [], ev("window.__csp")
    assert not erros, erros
    p.close()
    print("OK · entrada: Google chama o provedor google com retorno ao aplicativo; erro aparece e some; Apple escondida com o provedor desligado; marca do cabeçalho; sem violação de CSP")

    # 2 · Provedor Apple ligado: o botão aparece ao lado e chama o provedor apple.
    p, pedidos, erros = abrir(browser, apple=True)
    p.wait_for_selector("#btnLoginApple:not([hidden])")
    ev = p.evaluate
    assert p.locator("#btnLoginApple").inner_text().strip() == "Entrar com Apple"
    assert not ev("$('#loginRodapeApple').hidden")
    caixa_g, caixa_a = p.locator("#btnLoginGoogle").bounding_box(), p.locator("#btnLoginApple").bounding_box()
    assert caixa_a["y"] > caixa_g["y"] and abs(caixa_a["width"] - caixa_g["width"]) < 1, "Apple junto do Google, mesma largura"
    p.locator("#btnLoginApple").tap()
    p.wait_for_function("() => (__oauth.length===1)")
    assert ev("__oauth[0]") == {"provider": "apple", "redirectTo": ORIGEM}
    ev("window.__falha=true")
    p.locator("#btnLoginApple").tap()
    p.wait_for_function("() => ($('#loginErro').textContent.length>0)")
    assert ev("$('#loginErro').textContent") == "Não consegui abrir o login agora. Confira a internet e tente de novo."
    assert ev("window.__csp") == [] and not erros
    p.close()
    print("OK · Apple: aparece sozinha quando o provedor está ligado, logo abaixo do Google; chama o provedor apple; mesmo tratamento de erro")

    # 3 · Auth inacessível: a Apple continua escondida e o Google funciona.
    p, pedidos, erros = abrir(browser, apple=None)
    p.wait_for_selector("#telaLogin:not([hidden])")
    p.wait_for_timeout(600)
    assert pedidos and not p.locator("#btnLoginApple").is_visible()
    p.locator("#btnLoginGoogle").tap()
    p.wait_for_function("() => (__oauth.length===1 && __oauth[0].provider==='google')")
    assert not erros
    p.close()
    print("OK · sem resposta do Auth, a Apple fica escondida (nunca leva a uma página de erro) e o Google entra")

    # 4 · Sem o SDK (sem internet): a porta abre com os botões desligados e o aviso.
    p, pedidos, erros = abrir(browser, apple=True, sdk=False)
    p.wait_for_selector("#telaLogin:not([hidden])", timeout=15000)
    ev = p.evaluate
    assert ev("$('#btnLoginGoogle').disabled && $('#btnLoginApple').disabled && $('#btnLoginApple').hidden")
    assert ev("$('#loginErro').textContent") == "Reabra com internet para carregar o acesso."
    assert not pedidos, "sem SDK não se consulta o Auth"
    assert not erros, erros
    p.close()
    print("OK · sem internet: botões desligados, Apple fora e o aviso de sempre")

    # 5 · Endereço de demonstração: o modo de teste continua a entrar direto.
    p, pedidos, erros = abrir(browser, apple=True, base=DEMO)
    p.wait_for_selector(".hero")
    assert p.evaluate("DEMO && $('#telaLogin').hidden") and not pedidos and not erros
    p.close()
    print("OK · demonstração: nenhuma tela de entrada, nenhuma consulta ao Auth")

    # 6 · Larguras de 320 a 1.440 px, telefone e computador: sem rolagem lateral,
    # cartão inteiro alcançável e botões com área de toque.
    for largura, altura, movel in [(320, 640, True), (360, 740, True), (390, 844, True), (430, 932, True),
                                   (768, 1024, True), (1024, 768, False), (1280, 800, False), (1440, 900, False)]:
        p, _, erros = abrir(browser, apple=True, largura=largura, altura=altura, movel=movel)
        p.wait_for_selector("#btnLoginApple:not([hidden])")
        assert sem_rolagem_lateral(p), largura
        for b in ["#btnLoginGoogle", "#btnLoginApple"]:
            p.locator(b).scroll_into_view_if_needed()
            caixa = p.locator(b).bounding_box()
            assert caixa["height"] >= 48 and caixa["width"] >= min(220, largura - 80), (largura, b, caixa)
        lado = p.evaluate("(()=>{const c=$('.login-convite').getBoundingClientRect(),k=$('.login-caixa').getBoundingClientRect();return c.right<=k.left})()")
        assert lado == (largura > 800), (largura, lado)
        if CAPTURAS and (largura, altura) in [(390, 844), (1440, 900)]:
            nome = "telefone" if movel else "computador"
            p.screenshot(path=f"docs/revisao15/entrada-{nome}-com-apple.png")
        assert not erros
        p.close()
    if CAPTURAS:
        for largura, altura, movel, nome in [(390, 844, True, "telefone"), (1440, 900, False, "computador")]:
            p, _, _ = abrir(browser, apple=False, largura=largura, altura=altura, movel=movel)
            p.wait_for_selector("#telaLogin:not([hidden])")
            p.wait_for_timeout(400)
            p.screenshot(path=f"docs/revisao15/entrada-{nome}.png")
            p.evaluate("$('#loginErro').textContent='Não consegui abrir o login agora. Confira a internet e tente de novo.'")
            if nome == "telefone":
                p.screenshot(path="docs/revisao15/entrada-telefone-erro.png", full_page=True)
            p.close()
        print("OK · capturas em docs/revisao15/")
    print("OK · larguras de 320 a 1.440 px: sem rolagem lateral, botões de toque largos, duas colunas só acima de 800 px")
    browser.close()
