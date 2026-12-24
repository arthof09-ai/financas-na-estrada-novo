"""Revisão 21 · os alvos restantes, com os instrumentos da 20 (medir20.py).

  python tests/medir21.py [--json]       área de toque de cada alvo e largura
  python tests/medir21.py --fotos PASTA  telas inteiras, focos do teclado e
                                         secções abertas, para comparar pixels

Correr na revisão 20 e na 21 dá o antes/depois.
"""
from playwright.sync_api import sync_playwright
from shutil import which
import json, sys

sys.dont_write_bytecode = True
sys.path.insert(0, "tests")
import medir20
from medir19 import assentar, pagina

ALVOS = [
    ("Data", "hoje", ".navega button:nth-child(2)"),
    ("Gerenciar", "hoje", ".fontes h2 > .link"),
    ("Ver todos", "hoje", ".historicoDia h2 > .link"),
    ("Detalhes (metas)", "hoje", "#tela-hoje h2 > [data-go=metas]"),
    ("Detalhes da semana", "hoje", ".semanaCard details > summary"),
    ("Já paguei", "hoje", ".aviso-item [data-pago]"),
    ("Editar meta", "metas", "#editMeta"),
    ("Recordes: 1.º ano", "recordes", ".ano:not(.ano + .ano) > summary"),
    ("Recordes: ano do meio", "recordes", ".ano + .ano:has(+ .ano) > summary"),
    ("Recordes: último ano", "recordes", ".ano + .ano:not(:has(+ .ano)) > summary"),
    ("Ajustar recordes", "recordes", "#editRecordesBase"),
    ("Nova fonte", "perfil", "#tela-perfil h2 > [data-nova]"),
    ("Produto e custo", "perfil", "#configProduto > summary"),
    ("Apagar todos (excluído)", "perfil", "#pApagarTudo"),
]
medir20.ALVOS = ALVOS
_preparar = medir20.preparar


def preparar(p):
    """O mesmo dia da 20, com um terceiro ano de recordes: há um 'do meio'."""
    _preparar(p)
    p.evaluate("""()=>{for(let d=1;d<9;d++)S.lancamentos.push({id:'a24-'+d,data:'2024-03-0'+d,hora:'10:00',valor:90+d,fonte:'uber',nota:'',estado:'confirmado'});
      cacheDados=null;render()}""")


medir20.preparar = preparar


def fotos_abertas(browser, pasta):
    """Secções abertas: a camada não pode aparecer nem tapar o conteúdo."""
    for largura, altura in [(320, 640), (390, 844), (1280, 800)]:
        p = pagina(browser, largura, altura)
        preparar(p)
        for tela in ["hoje", "recordes", "perfil"]:
            p.evaluate("s=>{irPara(s);$$('.tela.ativa details').forEach(d=>d.open=true)}", tela)
            assentar(p)
            p.screenshot(path=f"{pasta}/abertas-{largura}-{tela}.png", full_page=True)
        p.close()


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=which("chromium"))
        if "--fotos" in sys.argv:
            pasta = sys.argv[sys.argv.index("--fotos") + 1]
            medir20.fotos(browser, pasta)
            fotos_abertas(browser, pasta)
        else:
            r = medir20.areas(browser)
            if "--json" in sys.argv:
                print(json.dumps(r, ensure_ascii=False))
            else:
                for nome, por in r.items():
                    print(f"{nome:24}", " | ".join(f"{l}: {a}x{b} -> {c}x{d}" for l, (a, b, c, d) in por.items()))
        browser.close()
