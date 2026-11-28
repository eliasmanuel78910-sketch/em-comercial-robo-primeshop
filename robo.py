# Robô da PrimeShop na NUVEM (GitHub Actions) — pausa de sábado e religação de domingo sem depender do PC.
# Criado a 28/11/2026. Repositório público: só ids nos registos. O PC (tarefas pausa-sabado-campanhas / religar-domingo-campanhas) fica de reserva.
# Uso: python3 robo.py testar | pausar | religar
# A chave vem do segredo META_ACCESS_TOKEN do GitHub e NUNCA se escreve.
# Sai com código 1 se algo falhar -> o GitHub manda email ao dono da conta.
import json, os, sys, pathlib, datetime as dt, urllib.request, urllib.parse, urllib.error
CONTA = "act_2036137796999856"
G = "https://graph.facebook.com/v23.0/"
# Palavras dos produtos sem stock (nunca religar): vêm do segredo NUNCA_RELIGAR, separadas por vírgulas.
# O repositório é público: nada de nomes de campanhas nos registos nem nos ficheiros — só números (ids).
NUNCA_RELIGAR = [k.strip().upper() for k in os.environ.get("NUNCA_RELIGAR", "").split(",") if k.strip()]
LUANDA = dt.timezone(dt.timedelta(hours=1))
EST = pathlib.Path(__file__).parent / "estado"
T = os.environ.get("META_ACCESS_TOKEN") or sys.exit("ERRO: falta o segredo META_ACCESS_TOKEN no GitHub.")

def pedir(path, dados=None, **p):
    try:
        if dados is None:
            p["access_token"] = T
            r = urllib.request.urlopen(G + path + "?" + urllib.parse.urlencode(p), timeout=60)
        else:
            r = urllib.request.urlopen(urllib.request.Request(G + path, method="POST",
                data=urllib.parse.urlencode({**dados, "access_token": T}).encode()), timeout=60)
        return json.load(r)
    except urllib.error.HTTPError as e:
        try: m = json.load(e).get("error", {}).get("message")
        except Exception: m = e.code
        print("ERRO da Meta:", m); sys.exit(1)
    except urllib.error.URLError as e:
        print("ERRO de rede:", e.reason); sys.exit(1)

def hora(s):
    return dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%S%z") if s else None

def activas():
    j = pedir(CONTA + "/campaigns", fields="id,name,daily_budget,start_time,stop_time", limit=300,
              filtering=json.dumps([{"field": "effective_status", "operator": "IN", "value": ["ACTIVE"]}]))
    return j.get("data", [])

def mudar(ids, novo):
    res = []
    for i in ids:
        pedir(i, dados={"status": novo})
        e = pedir(i, fields="status,effective_status")
        res.append({"id": i, "status": e.get("status"), "ok": e.get("status") == novo})
        print(i, "|", e.get("status"), "/", e.get("effective_status"), "" if res[-1]["ok"] else "⚠ NÃO MUDOU")
    return res

agora = dt.datetime.now(LUANDA)
modo = (sys.argv[1] if len(sys.argv) > 1 else "testar").strip().lower()

if modo == "testar":
    a = pedir(CONTA, fields="name,account_status")
    cs = activas()
    print("Ligação OK · estado da conta", a.get("account_status"), "· campanhas activas:", len(cs),
          "· palavras sem stock:", len(NUNCA_RELIGAR))
    for c in cs: print("  ", c["id"])
    sys.exit(0 if a.get("account_status") == 1 else 1)

if modo == "pausar":
    f = EST / f"{agora.date()}-primeshop.json"
    if f.exists(): print("A pausa de hoje já foi feita:", f.name); sys.exit(0)
    lista, fora = [], []
    for c in activas():
        ini, fim = hora(c.get("start_time")), hora(c.get("stop_time"))
        if ini and ini > agora: fora.append(c["id"]); continue
        if fim and fim < agora: continue
        lista.append(c)
    res = mudar([c["id"] for c in lista], "PAUSED")
    f.write_text(json.dumps({"pausa": {"hora": agora.strftime("%Y-%m-%d %H:%M"), "campanhas": res, "fora": fora}},
                            ensure_ascii=False, indent=1), encoding="utf-8")
    erros = [r for r in res if not r["ok"]]
    print(f"{len(res) - len(erros)} de {len(res)} ficaram PAUSED.", "Começam depois (não pausadas):", fora)
    sys.exit(1 if erros else 0)

if modo == "religar":
    f = EST / f"{agora.date() - dt.timedelta(days=1)}-primeshop.json"
    if not f.exists(): print("⚠ Lista de sábado não encontrada — nada religado."); sys.exit(1)
    d = json.loads(f.read_text(encoding="utf-8"))
    if "religacao" in d: print("A religação já foi feita."); sys.exit(0)
    ids, parados = [], []
    for c in d["pausa"]["campanhas"]:
        if not c["ok"]: continue
        nome = (pedir(c["id"], fields="name").get("name") or "").upper()
        if any(k in nome for k in NUNCA_RELIGAR): parados.append(c["id"]); continue
        ids.append(c["id"])
    res = mudar(ids, "ACTIVE")
    d["religacao"] = {"hora": agora.strftime("%Y-%m-%d %H:%M"), "campanhas": res, "paradas": parados}
    f.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    erros = [r for r in res if not r["ok"]]
    print(f"{len(res) - len(erros)} de {len(res)} ficaram ACTIVE.", "Ficam paradas (sem stock):", parados)
    sys.exit(1 if erros else 0)

print("Modo desconhecido:", modo); sys.exit(1)
