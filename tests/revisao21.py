"""Revisão 21 · os alvos restantes com 44 px de toque e o desenho igual.

Os instrumentos são os da revisão 20. O que é novo aqui são as fronteiras
sensíveis, provadas com toques reais: data x setas, "Ver todos" x primeiro
lançamento e os anos dos recordes, encostados uns aos outros. A comparação do
visível com a revisão 20 está em TESTES-REVISAO-21.txt.
"""
from shutil import which
from subprocess import check_output
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, "tests")
import medir19, medir20, medir21
from medir19 import assentar, pagina

mini = "--min" in sys.argv
if not mini:
    original = medir19.servir

    def servir(r):
        arq = urlparse(r.request.url).path[1:]
        if r.request.url.startswith(medir19.URL) and arq == "app.min.css":
            return r.fulfill(path="app.css")
        if r.request.url.startswith(medir19.URL) and arq == "app.min.js":
            return r.fulfill(content_type="application/javascript", body=check_output(["node", "--input-type=module", "-e", "import {fontes} from './fontes.mjs';process.stdout.write(fontes())"]))
        return original(r)

    medir19.servir = servir

# Desliga só as camadas desta revisão, para comparar com e sem elas.
SEM = """()=>{window.sem21=new CSSStyleSheet();sem21.replaceSync(`:is(#tela-hoje h2 > .link.acao,.navega button:not([data-dia]),.semanaCard details > summary,
  .aviso-item [data-pago],#editMeta,#tela-recordes .ano > summary,#editRecordesBase,#tela-perfil h2 > [data-nova],#configProduto > summary)::after{content:none!important}`)}"""

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=which("chromium"))
    print("Revisão 21 ·", "minificado" if mini else "fontes")
    p = pagina(browser)
    assert p.evaluate("REVISAO_APP===21")
    p.close()

    # 1 · 44 px em todos, com uma exceção declarada e uma exclusão pedida.
    r = medir20.areas(browser)
    assert list(r) == [a[0] for a in medir21.ALVOS], list(r)
    for nome, por in r.items():
        assert len(por) == len(medir20.LARGURAS), (nome, por)
        for largura, (vl, va, tl, ta) in por.items():
            if nome in ("Recordes: ano do meio", "Apagar todos (excluído)"):
                assert abs(ta - va) <= 1, (nome, largura, va, ta)
            else:
                assert tl >= 44 and ta >= 44, (nome, largura, tl, ta)
    print("OK · 12 alvos com 44 px ou mais em 6 larguras; o ano do meio dos recordes fica como estava (sem espaço) e Apagar todos os dados não mudou (excluído)")

    # 2 · Nenhum vizinho perde área, com as secções fechadas e abertas.
    for perfil in "03":
        for largura, altura in medir20.LARGURAS:
            p = pagina(browser, largura, altura, perfil)
            medir21.preparar(p)
            p.evaluate(SEM)
            for tela in ["hoje", "metas", "recordes", "perfil"]:
                for abertas in (False, True):
                    p.evaluate("([s,a])=>{irPara(s);if(a)$$('.tela.ativa details').forEach(d=>d.open=true)}", [tela, abertas])
                    assentar(p)
                    mal, pontos = p.evaluate("""()=>{
                      const todos=$$('.page button,.page a,.page summary,.page input,.page select,.page [role=button]').filter(e=>e.offsetWidth),mal=[];let pontos=0;
                      for(const e of todos){
                        e.scrollIntoView({block:'center'});
                        const r=e.getBoundingClientRect(),ps=[];
                        for(const fx of [.01,.1,.25,.5,.75,.9,.99])for(const fy of [.01,.1,.25,.5,.75,.9,.99])ps.push([r.left+r.width*fx,r.top+r.height*fy]);
                        document.adoptedStyleSheets=[sem21];
                        const antes=ps.map(q=>dono(...q));
                        document.adoptedStyleSheets=[];
                        ps.forEach((q,k)=>{if(antes[k]!==e)return;pontos++;const d=dono(...q);if(d!==e)mal.push([e.id||e.textContent.trim().slice(0,20),d?.textContent.trim().slice(0,20)])});
                      }
                      return [mal,pontos]}""")
                    assert pontos > 100 and mal == [], (perfil, largura, tela, abertas, mal[:4])
                    assert p.evaluate("document.documentElement.scrollWidth<=innerWidth"), (largura, tela)
            p.close()
    print("OK · nenhum botão, ligação, secção ou campo das quatro telas perdeu área, com as secções fechadas e abertas; sem rolagem lateral")

    # 3 · Fronteiras com toques reais. O Chrome puxa um toque no vazio para o
    # alvo mais próximo, por isso só o dedo prova. Nenhum clique chega ao app.
    p = pagina(browser)
    medir21.preparar(p)
    p.evaluate(SEM)
    p.evaluate("""()=>{window.addEventListener('click',e=>{window.__q=e.target.closest('button,a,summary,input');e.stopImmediatePropagation();e.preventDefault()},true);
      window.quem=()=>{const d=window.__q;window.__q=null;return !d?'':d.matches('.navega [data-dia]:first-child')?'<':d.matches('.navega [data-dia]')?'>':d.matches('.navega button')?'D':
        d.matches('.historicoDia h2 > .link')?'V':d.closest('.historicoDia')?'L':d.matches('.ano > summary')?String($$('.ano > summary').indexOf(d)):'?'}}""")

    def varrer(pontos, sem):
        p.evaluate("s=>{document.adoptedStyleSheets=s?[sem21]:[]}", sem)
        lido = ""
        for x, y in pontos:
            p.evaluate("window.__q=null")
            p.touchscreen.tap(x, y)
            p.wait_for_timeout(25)
            lido += p.evaluate("quem()") or "."
        p.evaluate("document.adoptedStyleSheets=[]")
        return lido

    def caixa(sel):
        return p.evaluate("s=>{const r=$(s).getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]}", sel)

    # Data x setas: com e sem a camada, a divisão é a mesma a menos de 1 px, em
    # nove alturas; e o que fica fora da largura da data é sempre da seta.
    d = caixa(".navega button:nth-child(2)")
    for y in (d[1] - 6, d[1] - 3, d[1] - 1, d[1] + 1, d[1] + 20, d[3] - 1, d[3] + 0.5, d[3] + 3, d[3] + 6):
        for lado, seta in ((0, "<"), (2, ">")):
            fila = [(d[lado] + dx, y) for dx in range(-8, 9)]
            antes, depois = varrer(fila, True), varrer(fila, False)
            assert set(depois) == {seta, "D"}, (y, depois)
            assert 0 <= antes.count(seta) - depois.count(seta) <= 1, (y, antes, depois)
            assert set(depois[:7] if lado == 0 else depois[9:]) == {seta}, (y, depois)
            if y == d[1] + 20:
                assert antes == depois, "no meio dos botões nada muda"

    # "Ver todos" x primeiro lançamento, com 4 px entre eles.
    p.evaluate("$('.historicoDia h2 > .link').scrollIntoView({block:'center'})")
    p.wait_for_timeout(450)
    v = caixa(".historicoDia h2 > .link")
    x = (v[0] + v[2]) / 2
    col = varrer([(x, v[3] + dy) for dy in range(-6, 13)], False)
    # Até 1 px abaixo do desenho é de Ver todos; a partir de 3, do lançamento.
    assert set(col[:7]) == {"V"} and set(col[9:]) == {"L"}, col

    # Anos dos recordes: na linha onde se tocam, nada mudou.
    p.evaluate("irPara('recordes')")
    p.evaluate("$$('.ano')[1].scrollIntoView({block:'center'})")
    p.wait_for_timeout(450)
    a = caixa(".ano + .ano > summary")
    linha = [(a[0] + 60, a[1] + dy) for dy in range(-10, 50, 3)]
    depois, antes = varrer(linha, False), varrer(linha, True)
    assert depois == antes and set("012") <= set(depois), (antes, depois)
    p.close()
    print("OK · com toques reais: data e setas dividem-se no mesmo sítio, a menos de 1 px, Ver todos não tira toques ao primeiro lançamento, e entre os anos dos recordes nada mudou")

    # 4 · Dois avisos seguidos: as áreas de "Já paguei" não se tocam.
    p = pagina(browser)
    medir21.preparar(p)
    r = p.evaluate("""()=>{const l=$('.aviso-item [data-pago]').closest('.aviso-item'),c=l.cloneNode(true);l.after(c);l.scrollIntoView({block:'center'});
      return [areaToque($('button',l)).toque[3]+scrollY,areaToque($('button',c)).toque[1]+scrollY]}""")
    assert r[1] - r[0] > 4, r
    p.close()

    # 5 · Toques reais nas bordas novas, fora do desenho: a ação certa.
    p = pagina(browser)
    erros = []
    p.on("pageerror", lambda e: erros.append(e.stack))
    medir21.preparar(p)
    ev = p.evaluate

    def tocar(tela, sel, dy):
        ev("s=>{fecharTudo();irPara(s)}", tela)
        assentar(p)
        ev("s=>$(s).scrollIntoView({block:'center'})", sel)
        p.wait_for_timeout(100)
        c = ev("s=>{const r=$(s).getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]}", sel)
        p.touchscreen.tap((c[0] + c[2]) / 2, c[1] + dy if dy < 0 else c[3] + dy)
        assentar(p)

    for sel, destino, bordas in [(".fontes h2 > .link", "perfil", (-5, 3)), (".historicoDia h2 > .link", "lancamentos", (-6, 1)), ("#tela-hoje h2 > [data-go=metas]", "metas", (-5, 3))]:
        for dy in bordas:
            tocar("hoje", sel, dy)
            assert ev("UI.secao") == destino, (sel, dy)
    tocar("hoje", ".navega button:nth-child(2)", -0.6)
    assert ev("UI.secao") == "calendario"
    for tela, sel, bordas in [("hoje", ".semanaCard details > summary", (-3, 3)), ("perfil", "#configProduto > summary", (-2, 2)), ("recordes", ".ano:not(.ano + .ano) > summary", (-4,)),
                              ("recordes", ".ano + .ano:not(:has(+ .ano)) > summary", (4,))]:
        for dy in bordas:
            tocar(tela, sel, dy)
            assert ev("s=>$(s).parentElement.open", sel), (sel, dy)
            ev("s=>{$(s).parentElement.open=false;UI.abertos?.clear?.()}", sel)
    for tela, sel, bordas in [("metas", "#editMeta", (-1.5, 1.5)), ("recordes", "#editRecordesBase", (-1.5, 1.5)), ("perfil", "#tela-perfil h2 > [data-nova]", (-5, 3)), ("hoje", ".aviso-item [data-pago]", (1.5,))]:
        for dy in bordas:
            n = ev("vezesGuardado")
            tocar(tela, sel, dy)
            assert ev("n=>!!$('.aberto')||vezesGuardado>n", n), (sel, dy)
    assert not erros, erros
    p.close()
    print("OK · toques reais fora do desenho acertam na ação certa nos 12 alvos; dois Já paguei seguidos não se tocam")
    browser.close()
