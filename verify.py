"""Verificação headless do BossForge: bestiário, CRUD, JSON, batalha, biblioteca."""
import asyncio
import functools
import http.server
import json
import threading
from pathlib import Path

from playwright.async_api import async_playwright

ROOT = Path("/home/hatch/workspace/bossforge")
CHROME = "/home/hatch/workspace/mazora-run/chrome-headless-shell-linux64/chrome-headless-shell"
PORT = 8345
URL = f"http://127.0.0.1:{PORT}/index.html"

CHECKS = []


def check(name, ok, detail=""):
    CHECKS.append((name, ok, detail))
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""))


def serve():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


async def main():
    serve()
    errors = []
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
        page = await browser.new_page(viewport={"width": 1600, "height": 1000})
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" and "Failed to load resource" not in m.text else None)
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("dialog", lambda d: asyncio.ensure_future(d.accept()))
        await page.goto(URL)
        await page.wait_for_timeout(600)

        count = lambda: page.evaluate("() => document.querySelectorAll('#enemyList .enemy').length")
        async def stats():
            return await page.locator("#statsLine").inner_text()

        # 1. exemplo abre com 6 inimigos e 1 chefe
        check("exemplo abre com 6 inimigos", await count() == 6, f"count={await count()}")
        st = await stats()
        check("exemplo tem 1 chefe", "1" in st and "chefe" in st, st)
        check("stats mostram XP total", "XP total" in st, st)

        # 2. mascote Lia 166 px opacos
        mascot = await page.evaluate("""() => {
          const c = document.getElementById('mascot');
          const d = c.getContext('2d').getImageData(0,0,16,16).data;
          let n=0; for(let i=3;i<d.length;i+=4) if(d[i]>0) n++;
          return n; }""")
        check("mascote Lia 166 px opacos", mascot == 166, f"px={mascot}")

        # 3. os 8 ícones desenham e são todos diferentes
        icons = await page.evaluate("""() => {
          const out = {};
          for (const t of ['slime','esqueleto','morcego','golem','dragao','fantasma','aranha','serpente']) {
            const c = document.createElement('canvas'); c.width=16; c.height=16;
            drawIconInto(c, t);
            out[t] = c.toDataURL();
          }
          return out; }""")
        distinct = len(set(icons.values()))
        check("8 ícones distintos", distinct == 8, f"distintos={distinct}")

        # 4. filtros e busca
        await page.locator("#filterType").select_option("dragao")
        check("filtro por tipo dragão → 1", await count() == 1)
        await page.locator("#filterType").select_option("")
        await page.locator("#filterElement").select_option("fogo")
        check("filtro por elemento fogo → 1", await count() == 1)
        await page.locator("#filterElement").select_option("")
        await page.locator("#searchName").fill("slime")
        check("busca por nome 'slime' → 1", await count() == 1)
        await page.locator("#searchName").fill("")

        # 5. criar inimigo pelo formulário
        await page.locator("#btnNew").click()
        await page.locator("#fName").fill("Teste de Fogo")
        await page.locator("#fType").select_option("fantasma")
        await page.locator("#fHp").fill("77")
        await page.locator("#btnSaveEnemy").click()
        await page.wait_for_timeout(200)
        check("criar inimigo → 7 no bestiário", await count() == 7, f"count={await count()}")

        # 6. editar nome
        await page.locator("#enemyList .enemy:last-child").click()
        await page.locator("#fName").fill("Teste de Fogo Editado")
        await page.locator("#btnSaveEnemy").click()
        await page.wait_for_timeout(200)
        names = await page.evaluate("() => [...document.querySelectorAll('#enemyList .enemy .name')].map(e=>e.textContent)")
        check("editar nome", any("Editado" in n for n in names), str(names))

        # 7. trocar o tipo altera o desenho (preview)
        before = await page.evaluate("() => document.getElementById('iconPreview').toDataURL()")
        await page.locator("#fType").select_option("golem")
        after = await page.evaluate("() => document.getElementById('iconPreview').toDataURL()")
        check("trocar tipo altera o desenho", before != after)

        # 8. adicionar ataque
        n_att = await page.evaluate("() => document.querySelectorAll('#attackList .subrow').length")
        await page.locator("#btnAddAttack").click()
        n_att2 = await page.evaluate("() => document.querySelectorAll('#attackList .subrow').length")
        check("adicionar ataque", n_att2 == n_att + 1, f"{n_att}→{n_att2}")

        # 9. chefe mostra caixa de fases; adicionar fase
        await page.locator("#fBoss").check()
        phase_visible = await page.evaluate("() => !document.getElementById('phaseBox').classList.contains('hidden')")
        check("chefe mostra caixa de fases", phase_visible)
        n_ph = await page.evaluate("() => document.querySelectorAll('#phaseList .subrow').length")
        await page.locator("#btnAddPhase").click()
        n_ph2 = await page.evaluate("() => document.querySelectorAll('#phaseList .subrow').length")
        check("adicionar fase de chefe", n_ph2 == n_ph + 1, f"{n_ph}→{n_ph2}")
        await page.locator("#btnSaveEnemy").click()
        await page.wait_for_timeout(200)

        # 10. duplicar
        await page.locator("#enemyList .enemy:last-child").click()
        await page.locator("#btnDuplicate").click()
        await page.wait_for_timeout(200)
        check("duplicar inimigo → 8", await count() == 8, f"count={await count()}")

        # 11. aleatório
        await page.locator("#btnRandom").click()
        await page.wait_for_timeout(200)
        check("inimigo aleatório → 9", await count() == 9, f"count={await count()}")

        # 12. excluir
        await page.locator("#enemyList .enemy:last-child").click()
        await page.locator("#btnDelete").click()
        await page.wait_for_timeout(200)
        check("excluir inimigo → 8", await count() == 8, f"count={await count()}")

        # 13. export JSON real
        async with page.expect_download() as dl_info:
            await page.locator("#btnExport").click()
        dl = await dl_info.value
        path = ROOT / "capturas" / "_export_test.json"
        await dl.save_as(path)
        data = json.loads(path.read_text())
        check("export JSON válido do app", data.get("app") == "bossforge" and len(data.get("enemies", [])) == 8, f"enemies={len(data.get('enemies', []))}")
        path.unlink()

        # 14. import rejeita JSON de outro app e texto não-JSON
        (ROOT / "capturas" / "_other.json").write_text(json.dumps({"app": "mapforge", "enemies": []}))
        await page.locator("#importFile").set_input_files(str(ROOT / "capturas" / "_other.json"))
        await page.wait_for_timeout(300)
        toast1 = await page.locator("#toast").inner_text()
        check("JSON de outro app rejeitado", "não é do BossForge" in toast1, toast1)
        (ROOT / "capturas" / "_bad.txt").write_text("isto não é json {")
        await page.locator("#importFile").set_input_files(str(ROOT / "capturas" / "_bad.txt"))
        await page.wait_for_timeout(300)
        toast2 = await page.locator("#toast").inner_text()
        check("texto não-JSON rejeitado", "não é JSON" in toast2, toast2)

        # 15. import válido cria conjunto
        good = {"app": "bossforge", "version": 1, "name": "Importado Teste",
                "enemies": [{"name": "Importado 1", "desc": "", "type": "slime", "element": "veneno",
                             "behavior": "erratico", "level": 1, "hp": 10, "atk": 2, "def": 1, "vel": 3,
                             "xp": 5, "gold": 2, "weakness": "fogo", "resistance": "veneno",
                             "attacks": [{"name": "Pulo", "dmg": 3, "type": "fisico"}], "loot": [], "boss": False, "phases": []}]}
        (ROOT / "capturas" / "_good.json").write_text(json.dumps(good))
        await page.locator("#importFile").set_input_files(str(ROOT / "capturas" / "_good.json"))
        await page.wait_for_timeout(300)
        check("import válido cria conjunto com 1 inimigo", await count() == 1, f"count={await count()}")
        check("import usa o nome do arquivo", "Importado Teste" in await page.locator("#setName").inner_text())
        for f in ["_other.json", "_bad.txt", "_good.json"]:
            (ROOT / "capturas" / f).unlink(missing_ok=True)

        # 16. biblioteca + autosave sobrevivem a reload
        await page.locator("#btnLibSave").click()
        await page.wait_for_timeout(200)
        lib_opts = await page.evaluate("() => document.querySelectorAll('#librarySelect option').length")
        check("biblioteca guarda o conjunto", lib_opts >= 1, f"options={lib_opts}")
        await page.reload()
        await page.wait_for_timeout(600)
        check("autosave sobrevive a reload", await count() == 1, f"count={await count()}")
        lib_opts2 = await page.evaluate("() => document.querySelectorAll('#librarySelect option').length")
        check("biblioteca sobrevive a reload", lib_opts2 >= 1)

        # 17. novo conjunto vazio
        await page.locator("#btnNewSet").click()
        await page.wait_for_timeout(200)
        check("novo conjunto vazio", await count() == 0, f"count={await count()}")

        # 18. voltar ao exemplo via biblioteca
        await page.locator("#btnLibLoad").click()
        await page.wait_for_timeout(300)
        # a biblioteca tem o conjunto importado (1 inimigo); carrega ele
        check("carregar da biblioteca", await count() == 1)
        # restaura o exemplo: limpa e recarrega a página com o preset
        await page.evaluate("() => { localStorage.clear(); location.reload(); }")
        await page.wait_for_timeout(600)
        check("exemplo restaurado com 6 inimigos", await count() == 6, f"count={await count()}")

        # 19. batalha: selecionar slime e começar
        await page.locator("#tabBtnBattle").click()
        await page.wait_for_timeout(200)
        opts = await page.evaluate("() => document.querySelectorAll('#battleEnemy option').length")
        check("seletor de batalha tem 6 inimigos", opts == 6, f"options={opts}")
        slime_id = await page.evaluate("() => { const o=[...document.querySelectorAll('#battleEnemy option')].find(o=>o.textContent.includes('Slime')); return o?o.value:null; }")
        await page.locator("#battleEnemy").select_option(slime_id)
        await page.wait_for_timeout(200)
        await page.locator("#btnStartBattle").click()
        await page.wait_for_timeout(300)
        check("batalha começa com botões de ataque ativos", await page.locator("#btnAtkFire").is_enabled())
        hp_before = await page.evaluate("() => document.getElementById('enemyHpText').textContent")
        check("barra do inimigo mostra 30 HP", "30 / 30" in hp_before, hp_before)

        # 20. ataque de fogo (fraqueza do slime) reduz HP
        await page.locator("#btnAtkFire").click()
        await page.wait_for_timeout(900)
        hp_after = await page.evaluate("() => document.getElementById('enemyHpText').textContent")
        check("ataque reduz HP do inimigo", "30 / 30" not in hp_after, hp_after)
        log_txt = await page.locator("#battleLog").inner_text()
        check("registro mostra 'Super efetivo'", "Super efetivo" in log_txt, log_txt[:120])

        # 21. defender e poção
        hero_hp_before = await page.evaluate("() => document.getElementById('heroHpText').textContent")
        await page.locator("#btnDefend").click()
        await page.wait_for_timeout(900)
        check("defender mantém a batalha ativa", await page.locator("#btnAtkFire").is_enabled())
        hero_hp_after_def = await page.evaluate("() => document.getElementById('heroHpText').textContent")
        check("defesa reduz o dano (Lia com 119+ HP)", "119" in hero_hp_after_def or "120" in hero_hp_after_def, hero_hp_after_def)
        await page.locator("#btnPotion").click()
        await page.wait_for_timeout(900)
        pot = await page.evaluate("() => document.getElementById('heroHpText').textContent")
        check("poção gasta 1 (3→2)", "poções: 2" in pot, pot)

        # 22. vitória contra o slime dá XP e ouro
        for _ in range(4):
            if await page.locator("#btnAtkFire").is_enabled():
                await page.locator("#btnAtkFire").click()
                await page.wait_for_timeout(900)
            else:
                break
        reward = await page.locator("#rewardLine").inner_text()
        check("vitória dá XP e ouro", "+12 XP" in reward and "+5" in reward, reward)
        status = await page.locator("#battleStatus").inner_text()
        check("status mostra vitória", "Vitória" in status, status)

        # 23. fase de chefe: dragão com ATQ alto da Lia
        await page.locator("#btnResetBattle").click()
        await page.wait_for_timeout(200)
        await page.locator("#heroAtk").fill("99")
        drag_id = await page.evaluate("() => { const o=[...document.querySelectorAll('#battleEnemy option')].find(o=>o.textContent.includes('Dragão')); return o?o.value:null; }")
        await page.locator("#battleEnemy").select_option(drag_id)
        await page.wait_for_timeout(200)
        await page.locator("#btnStartBattle").click()
        await page.wait_for_timeout(300)
        await page.locator("#btnAtkIce").click()
        await page.wait_for_timeout(900)
        log2 = await page.locator("#battleLog").inner_text()
        check("fase de chefe dispara ao HP cair", "FASE 1" in log2, log2[:200])
        hp_dragon = await page.evaluate("() => document.getElementById('enemyHpText').textContent")
        check("barra do dragão mostra fase", "fase:" in hp_dragon, hp_dragon)

        # 24. sem overflow horizontal em 390 px (editor e batalha)
        await page.set_viewport_size({"width": 390, "height": 844})
        await page.locator("#tabBtnBestiary").click()
        await page.wait_for_timeout(300)
        ov1 = await page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
        await page.locator("#tabBtnBattle").click()
        await page.wait_for_timeout(300)
        ov2 = await page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
        check("sem overflow em 390 px (editor)", ov1 == 0, f"overflow={ov1}px")
        check("sem overflow em 390 px (batalha)", ov2 == 0, f"overflow={ov2}px")

        await browser.close()

    print(f"\n{sum(1 for _, ok, _ in CHECKS if ok)}/{len(CHECKS)} checks OK — erros de JS: {len(errors)}")
    if errors:
        print("ERROS:", errors[:5])
    failed = [n for n, ok, _ in CHECKS if not ok]
    if failed:
        print("FALHARAM:", failed)
        raise SystemExit(1)
    assert not errors, "houve erros de JS"


if __name__ == "__main__":
    asyncio.run(main())
