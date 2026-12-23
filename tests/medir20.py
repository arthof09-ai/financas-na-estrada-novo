"""Revisão 20 · mede a área que responde ao toque, não a desenhada.

  python tests/medir20.py [--json]           área de cada alvo em cada largura
  python tests/medir20.py --fotos PASTA      telas inteiras, para comparar
                                             duas revisões pixel a pixel

A área mede-se perguntando ao navegador quem recebe o toque, de meio em meio
pixel, a partir do centro do alvo. Correr na revisão 19 e na 20 dá o
antes/depois.
"""
from pathlib import Path
from shutil import which
from playwright.sync_api import sync_playwright
import json, sys

sys.dont_write_bytecode = True
sys.path.insert(0, "tests")
from medir19 import assentar, pagina

LARGURAS = [(320, 640), (360, 740), (390, 844), (430, 932), (768, 1024), (1280, 800)]
# (nome, tela, seletor). A ordem é a prioridade da missão.
ALVOS = [
    ("Dia anterior", "hoje", "[aria-label='Dia anterior']"),
    ("Próximo dia", "hoje", "[aria-label='Próximo dia']"),
    ("Confirmar (banco)", "lancamentos", "[data-conf-tx]"),
    ("Ignorar (banco)", "lancamentos", "[data-ign-tx]"),
    ("+ Conta", "contas", "#addConta"),
    ("+ Investimento", "contas", "#addInv"),
    ("+ Cartão", "contas", "#addCartao"),
    ("+ Conta fixa", "contas", "#addComp"),
    ("Marcar como paga", "contas", "[data-paga-comp],[data-paga-cartao]"),
    ("Ver gastos", "contas", ".acoes-cartao [data-gastos-cartao]"),
    ("Pagar no banco", "contas", "[data-pagar-banco]"),
    ("Editar cartão", "contas", "[data-edit-cartao]"),
    ("Editar conta fixa", "contas", "[data-edit-comp]"),
]
JS = """()=>{
  window.dono=(x,y)=>document.elementFromPoint(x,y)?.closest('button,a,summary,input,select,textarea,label')||null;
  // Limites do toque [esquerda, topo, direita, base], pelo centro do alvo.
  window.areaToque=el=>{
    el.scrollIntoView({block:'center'});
    const r=el.getBoundingClientRect(),cx=r.x+r.width/2,cy=r.y+r.height/2;
    const ir=(dx,dy)=>{let n=0;while(dono(cx+dx*(n+.5),cy+dy*(n+.5))===el)n+=.5;return n};
    return {visivel:[r.left,r.top,r.right,r.bottom],toque:[cx-ir(-1,0),cy-ir(0,-1),cx+ir(1,0),cy+ir(0,1)]};
  }}"""


def preparar(p):
    p.evaluate(JS)
    # Num dia passado, "Próximo dia" fica ativo.
    p.evaluate("()=>{UI.dia=somaDias(hojeISO(),-1);render()}")


def areas(browser):
    saida = {}
    for largura, altura in LARGURAS:
        p = pagina(browser, largura, altura)
        preparar(p)
        for nome, tela, sel in ALVOS:
            p.evaluate("s=>{if(UI.secao!==s)irPara(s)}", tela)
            assentar(p)
            m = p.evaluate("s=>{const e=$$(s).find(x=>x.offsetWidth);return e&&areaToque(e)}", sel)
            if m:
                v, t = m["visivel"], m["toque"]
                saida.setdefault(nome, {})[str(largura)] = [round(v[2] - v[0], 1), round(v[3] - v[1], 1), round(t[2] - t[0]), round(t[3] - t[1])]
        p.close()
    return saida


def fotos(browser, pasta):
    Path(pasta).mkdir(parents=True, exist_ok=True)
    for perfil in "03":
        for largura, altura in [(320, 640), (390, 844), (1280, 800)]:
            p = pagina(browser, largura, altura, perfil)
            preparar(p)
            for tela in p.evaluate("SECOES_ATIVAS.map(s=>s.id)"):
                p.evaluate("s=>irPara(s)", tela)
                assentar(p)
                p.screenshot(path=f"{pasta}/{perfil}-{largura}-{tela}.png", full_page=True)
            # Também com o foco do teclado à vista em cada alvo.
            for i, (nome, tela, sel) in enumerate(ALVOS):
                p.evaluate("s=>irPara(s)", tela)
                assentar(p)
                p.keyboard.press("Tab")
                if p.evaluate("s=>{const e=$$(s).find(x=>x.offsetWidth);if(!e)return false;e.focus({focusVisible:true});e.scrollIntoView({block:'center'});return e.matches(':focus-visible')}", sel):
                    p.wait_for_timeout(450)  # o assentamento elástico da 19 acaba
                    p.screenshot(path=f"{pasta}/{perfil}-{largura}-foco{i:02}.png")
            p.close()


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=which("chromium"))
        if "--fotos" in sys.argv:
            fotos(browser, sys.argv[sys.argv.index("--fotos") + 1])
        else:
            r = areas(browser)
            if "--json" in sys.argv:
                print(json.dumps(r, ensure_ascii=False))
            else:
                for nome, por in r.items():
                    print(f"{nome:20}", " | ".join(f"{l}: {a}x{b} -> {c}x{d}" for l, (a, b, c, d) in por.items()))
        browser.close()
