"""Revisão 20 · área de toque maior, com o desenho igual.

Mede quem recebe o toque (não o que se desenha), toca de verdade nas bordas
novas e confere que nenhum vizinho perdeu área nem um toque cai na ação errada.
A comparação do visível com a revisão 19 faz-se com medir19.py --posicoes e
medir20.py --fotos nas duas; o resultado está em TESTES-REVISAO-20.txt.
"""
from shutil import which
from subprocess import check_output
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, "tests")
import medir19, medir20
from medir19 import assentar, pagina

mini = "--min" in sys.argv
if not mini:
    # Nos fontes: o mesmo servidor, com o código por minificar.
    original = medir19.servir

    def servir(r):
        arq = urlparse(r.request.url).path[1:]
        if r.request.url.startswith(medir19.URL) and arq == "app.min.css":
            return r.fulfill(path="app.css")
        if r.request.url.startswith(medir19.URL) and arq == "app.min.js":
            return r.fulfill(content_type="application/javascript", body=check_output(["node", "--input-type=module", "-e", "import {fontes} from './fontes.mjs';process.stdout.write(fontes())"]))
        return original(r)

    medir19.servir = servir

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=which("chromium"))
    print("Revisão 20 ·", "minificado" if mini else "fontes")

    p = pagina(browser)
    assert p.evaluate("REVISAO_APP===21")
    p.close()

    # 1 · Cada alvo tem 44 px de altura e de largura de toque. A única exceção,
    # declarada: "Próximo dia" até 390 px encontra a borda do ecrã (36 x 56).
    r = medir20.areas(browser)
    assert list(r) == [a[0] for a in medir20.ALVOS], list(r)
    for nome, por in r.items():
        assert len(por) == len(medir20.LARGURAS), (nome, por)
        for largura, (vl, va, tl, ta) in por.items():
            assert ta >= 44 and ta >= va, (nome, largura, ta)
            if nome == "Próximo dia" and int(largura) <= 390:
                assert (tl, ta) == (36, 56), (largura, tl, ta)
            else:
                assert tl >= 44, (nome, largura, tl)
    print("OK · área de toque de 44 px ou mais nos 13 alvos em 6 larguras; exceção declarada: Próximo dia com 36 x 56 até 390 px (borda do ecrã)")

    # 2 · Nenhum vizinho perde área, nenhuma área se sobrepõe e nada alarga a página.
    for perfil in "03":
        for largura, altura in medir20.LARGURAS:
            p = pagina(browser, largura, altura, perfil)
            medir20.preparar(p)
            for tela in ["hoje", "lancamentos", "contas"]:
                p.evaluate("s=>irPara(s)", tela)
                assentar(p)
                mal, pontos = p.evaluate("""()=>{
                  const novas=new CSSStyleSheet();
                  novas.replaceSync(':is(.navega [data-dia],[data-conf-tx],[data-ign-tx],#addConta,#addInv,#addCartao,#addComp,.acoes-cartao .link,.acoes-cartao .btn)::after{content:none!important}');
                  const todos=$$('.page button,.page a,.page summary,.page input,.page select').filter(e=>e.offsetWidth),mal=[];let pontos=0;
                  for(const e of todos){
                    e.scrollIntoView({block:'center'});
                    const r=e.getBoundingClientRect(),ps=[];
                    for(const fx of [.01,.1,.25,.5,.75,.9,.99])for(const fy of [.01,.1,.25,.5,.75,.9,.99])ps.push([r.left+r.width*fx,r.top+r.height*fy]);
                    document.adoptedStyleSheets=[novas];
                    const antes=ps.map(q=>dono(...q));
                    document.adoptedStyleSheets=[];
                    ps.forEach((q,k)=>{if(antes[k]!==e)return;pontos++;const d=dono(...q);if(d!==e)mal.push([e.id||e.textContent.trim().slice(0,20),d?.textContent.trim().slice(0,20)])});
                  }
                  return [mal,pontos]}""")
                assert pontos > 100, (tela, pontos)
                assert mal == [], (perfil, largura, tela, mal[:4])
                assert p.evaluate("document.documentElement.scrollWidth<=innerWidth"), (largura, tela)
            p.close()
    print("OK · dentro do desenho de cada botão, ligação e campo, o toque continua a ser do próprio: nenhum vizinho perdeu área; sem rolagem lateral")

    # 3 · Confirmar x Ignorar: entre os dois não responde nenhum.
    for largura, altura in medir20.LARGURAS:
        p = pagina(browser, largura, altura)
        medir20.preparar(p)
        p.evaluate("irPara('lancamentos')")
        assentar(p)
        r = p.evaluate("""()=>{const c=$('[data-conf-tx]'),i=$('[data-ign-tx]');c.scrollIntoView({block:'center'});
          const a=c.getBoundingClientRect(),b=i.getBoundingClientRect();
          // Sem dono nos 5 px do meio; no meio pixel junto ao contorno, igual a antes.
          const ler=()=>{const v=[];for(let x=a.right+.5;x<b.left-.25;x+=.5)for(let y=a.top-6;y<=a.bottom+6;y++){const d=dono(x,y);if(d===c||d===i)v.push([+(x-a.right).toFixed(1),y])}return v};
          const agora=ler(),sem=new CSSStyleSheet();sem.replaceSync(':is([data-conf-tx],[data-ign-tx])::after{content:none!important}');
          document.adoptedStyleSheets=[sem];const antes=ler();document.adoptedStyleSheets=[];
          return {vao:b.left-a.right,meio:agora.filter(q=>q[0]<=5).length,igual:JSON.stringify(agora)===JSON.stringify(antes),mesma:Math.abs(a.top-b.top)<1}}""")
        assert r["mesma"] and round(r["vao"]) == 6 and r["meio"] == 0 and r["igual"], (largura, r)
        p.close()
    print("OK · Confirmar e Ignorar: os 6 px entre eles continuam sem dono em toda a altura, nas 6 larguras")

    # 3b · Com o dedo é diferente: o Chrome puxa um toque no vazio para o alvo
    # mais próximo (já o fazia na 19). A fronteira tem de ficar a meio: do lado
    # de um botão nunca responde o outro. Aqui nenhum clique chega ao aplicativo.
    p = pagina(browser)
    medir20.preparar(p)
    p.evaluate("irPara('lancamentos')")
    assentar(p)
    p.evaluate("""()=>{window.addEventListener('click',e=>{const d=e.target.closest('button');window.__q=d?.matches('[data-conf-tx]')?'C':d?.matches('[data-ign-tx]')?'I':'.';
      e.stopImmediatePropagation();e.preventDefault()},true);$('[data-conf-tx]').scrollIntoView({block:'center'})}""")
    borda, topo = p.evaluate("(()=>{const r=$('[data-conf-tx]').getBoundingClientRect();return [r.right,r.top]})()")
    for dy in (1, 20, 39, 41):
        lido = ""
        for dx in range(-6, 13):
            p.evaluate("window.__q='.'")
            p.touchscreen.tap(borda + dx, topo + dy)
            p.wait_for_timeout(25)
            lido += p.evaluate("window.__q")
        # dx de -6 a 2 é o lado do Confirmar; de 4 a 12, o do Ignorar.
        assert set(lido[:9]) == {"C"} and set(lido[10:]) == {"I"}, (dy, lido)
    p.close()
    print("OK · com toques reais, a fronteira entre Confirmar e Ignorar fica a meio do espaço, também na altura nova: do lado de um nunca responde o outro")

    # 4 · Toque de verdade nas bordas novas, fora do desenho: cai na ação certa.
    p = pagina(browser)
    erros = []
    p.on("pageerror", lambda e: erros.append(e.stack))
    medir20.preparar(p)
    ev = p.evaluate

    def tocar(sel, dx, dy):
        """dx/dy: px para fora do desenho (negativo: esquerda/cima)."""
        ev("s=>$$(s).find(x=>x.offsetWidth).scrollIntoView({block:'center'})", sel)
        c = ev("s=>{const r=$$(s).find(x=>x.offsetWidth).getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]}", sel)
        x = c[0] + dx if dx < 0 else c[2] + dx if dx > 0 else (c[0] + c[2]) / 2
        y = c[1] + dy if dy < 0 else c[3] + dy if dy > 0 else (c[1] + c[3]) / 2
        p.touchscreen.tap(x, y)
        assentar(p)

    ev("()=>{UI.dia='2026-12-15';irPara('hoje')}")
    assentar(p)
    tocar("[aria-label='Dia anterior']", -14, 0)
    assert ev("UI.dia") == "2026-12-14"
    tocar("[aria-label='Próximo dia']", 8, 0)
    assert ev("UI.dia") == "2026-12-15"
    tocar("[aria-label='Próximo dia']", 0, 5)
    assert ev("UI.dia") == "2026-12-16"
    # No dia de hoje, "Próximo dia" está desligado também na área nova.
    ev("()=>{UI.dia=hojeISO();render()}")
    assentar(p)
    tocar("[aria-label='Próximo dia']", 8, 0)
    assert ev("UI.dia===hojeISO()&&!$('.aberto')")

    ev("irPara('contas')")
    assentar(p)
    for sel in ["#addConta", "#addInv", "#addCartao", "#addComp"]:
        titulo = ev("s=>{$(s).click();const t=$('#modal h3').textContent;fecharTudo();return t}", sel)
        assentar(p)
        for dy in (-3, 3):
            tocar(sel, 0, dy)
            assert ev("$('#modal.aberto h3')?.textContent") == titulo, (sel, dy)
            ev("fecharTudo()")
            assentar(p)
    tocar("[data-edit-comp]", 0, 1.5)
    assert ev("!!$('#modal.aberto')")
    ev("fecharTudo()")
    assentar(p)
    antes = ev("vezesGuardado")
    tocar("[data-paga-comp],[data-paga-cartao]", 0, -1.5)
    assert ev("n=>!!$('.aberto')||vezesGuardado>n", antes)
    ev("fecharTudo()")
    assentar(p)

    # Banco: na borda nova de Ignorar, ignora; na de Confirmar, lança.
    ev("irPara('lancamentos')")
    assentar(p)
    n, l = ev("[bancoPendentes.length,S.lancamentos.length]")
    guardado = ev("structuredClone(bancoPendentes)")
    tocar("[data-ign-tx]", 0, 1.5)
    if ev("!!$('#mConf')&&!!$('#modal.aberto')"):
        ev("$('#mConf').click()")
        assentar(p)
    assert ev("[bancoPendentes.length,S.lancamentos.length]") == [n - 1, l], "ignorar não lança"
    ev("g=>{bancoPendentes=g;render()}", guardado)
    assentar(p)
    tocar("[data-conf-tx]", 0, -1.5)
    assert ev("[bancoPendentes.length,S.lancamentos.length]") == [n - 1, l + 1], "confirmar lança"
    assert not erros, erros
    p.close()
    print("OK · toques reais fora do desenho acertam na ação certa (setas, + Conta e irmãos, Editar, Marcar como paga, Ignorar, Confirmar); seta desligada continua desligada")
    browser.close()
