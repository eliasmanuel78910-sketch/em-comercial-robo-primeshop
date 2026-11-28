# Robô da PrimeShop na nuvem (desde 28/11/2026)
- Sábado 18:00 (Luanda) pausa as campanhas activas da PrimeShop; domingo 18:00 religa só essas.
- Não depende do PC. As tarefas do PC fazem o mesmo e ficam de reserva (fazer duas vezes não estraga nada).
- Se algo falhar, o GitHub manda email. As listas ficam na pasta `estado`.
- A chave está no segredo META_ACCESS_TOKEN (Settings → Secrets → Actions). Nunca se escreve em ficheiros.
- Testar à mão: separador Actions → Fim-de-semana PrimeShop → Run workflow → modo «testar».
- Palavras dos produtos sem stock (nunca religar): segredo NUNCA_RELIGAR, separadas por vírgulas.
- Repositório público: os registos e a pasta `estado` só têm números (ids), nunca nomes de campanhas.
