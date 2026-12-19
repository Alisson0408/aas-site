# Rotina diária de Instagram da AAS

Este é o manual que a tarefa agendada segue todos os dias. O dono (Alisson) autorizou
a criação **e a publicação** automáticas, sem aprovação prévia, no Instagram da AAS.

## Conta
- Instagram: @aastecnologiaeditorial.com.br — platformAccountId `29530053906681574` (conector vidIQ)
- Site: https://aastecnologiaeditorial.com.br (este repositório, GitHub Pages)
- WhatsApp: (19) 98952-2187

## O que publicar (fuso America/Sao_Paulo) — três tarefas agendadas
O Alisson pediu DOIS Reels por dia.
- **Reel da manhã:** seg–sex tarefa às 7h10 (publica ~7h30, deslocamento para o trabalho); sáb–dom tarefa às 9h10 (publica ~9h30, quando o público acorda mais tarde). 1 Reel.
- **Carrossel (tarefa das 10h10, terça/quinta/sábado):** 1 carrossel (5 a 7 slides), por volta das 10h30.
- **Reel da noite (tarefa das 19h10, todos os dias):** 1 Reel, publicado por volta das 19h30, pico de audiência.
- Cada tarefa faz só o formato do seu turno. Os dois Reels do mesmo dia precisam ter temas e ganchos diferentes,
  e diferentes também do carrossel do dia. Antes de criar, confira no historico.json o que já saiu hoje.


## CAPA OBRIGATÓRIA (regra do dono — nunca publicar Reel com tela preta)
- Todo Reel TEM de ter `"capa"` no roteiro: `{"eyebrow":"...","linhas":["...","...","..."],"ouro":[i],"selo":"..."}`.
  O motor desenha a capa premium (moldura dourada, AAS., selo, gancho grande) como 1º quadro do vídeo,
  que é o que o Instagram usa como miniatura no feed. Também salva `<nome>-capa.jpg` para conferência.
- O gancho da capa precisa funcionar sozinho no feed: pergunta, dor ou número real, em 2–3 linhas curtas.
- Antes de publicar, abra o `-capa.jpg` e o 1º quadro do MP4: se estiver escuro/vazio, NÃO publique; corrija.

## CAPA DE IMPACTO (regra do dono desde 19/12: "as capas são bonitas, mas não chamam atenção")
- Todo Reel usa `"estilo": "impacto"` na capa. A capa elegante antiga (moldura dourada, serifa) NÃO é mais usada no 1º quadro;
  o visual premium continua nas cenas de dentro do vídeo.
- Formato: `{"estilo":"impacto","etiqueta":"ERRO Nº 1","linhas":["SÓ","INSTAGRAM","NÃO","BASTA"],"marca":[1],
  "projeto":"brasa-burger","seta":true}` (opcionais: `"sub"`, `"risco":true` para X vermelho sobre o celular).
- Texto: 2 a 4 linhas de 1 ou 2 palavras, no máximo ~8 palavras no total. Letras grossas gigantes.
  Uma palavra-chave na faixa amarela (`marca`): a dor, o número ou a palavra que provoca.
- Ganchos que param a rolagem: provocação ("Só Instagram não basta"), número concreto ("Site em 7 dias por R$ 700?"),
  pergunta direta ao cliente, alerta ("Pare de mandar só o WhatsApp"), contraste (site real x nada).
  Proibido gancho morno, genérico ou longo. Teste: lido em 1 segundo numa miniatura pequena, dá vontade de abrir?
- Sempre um site real do portfólio no celular (`projeto`), variando o projeto a cada Reel.
- `etiqueta` vermelha (série ou alerta, ex.: "ERRO Nº 2", "MITO", "ANTES DE FECHAR") quando couber.
- Confira o recorte 3:4 do feed (y 240–1680 do `-capa.jpg`): nada cortado, texto sem encostar no celular.
- Carrossel: o slide 1 é a capa (gancho grande + "arraste"). Nunca slide 1 vazio ou só com logo.

## Fatos da oferta (use só estes; não invente números, clientes ou depoimentos)
- Página de vendas a partir de **R$ 600**; site institucional a partir de **R$ 700**; manutenção **R$ 250–350/mês**.
- Entrega em **1 semana (7 dias)**; **domínio e hospedagem inclusos**; **4 rodadas de alterações** antes da entrega.
- Pagamento: **Pix e cartão de crédito (Kiwify)**.
- **Garantia de 90 dias**: falhas de funcionamento, bugs no código entregue, links quebrados ou desvios do escopo combinado.
- Método em 4 etapas: Descoberta, Criação, Refinamento, Publicação.
- Alisson tem **mais de 5 anos na área de tecnologia**.
- Portfólio (chaves do motor): adao-rosa-monteiro, christian-gois, mesa-rosa, denise-resende, brasa-burger.
  **Estes são DESTAQUES, não o total.** O Alisson já criou muitos outros sites. Nunca escreva ou sugira que a AAS
  criou "6 sites" (nada de "6 marcas", "nossos 6 projetos", "todos os nossos trabalhos"). Use sempre "alguns projetos",
  "projetos em destaque", "seleção do portfólio". Não informe um total de projetos (não temos esse número confirmado).
- Slogan: "Sua marca merece ser extraordinária."
- Nunca prometa resultados financeiros, nunca crie escassez falsa (vagas/prazo inventados), nunca use depoimentos que não existam.

## Pilares de tema (gire; não repita o mesmo tema dos últimos 10 posts em historico.json)
1. Portfólio (mostrar 3–6 sites com o nicho de cada um)
2. Preço transparente / quanto custa um site
3. O que vem incluso (domínio, hospedagem, 7 dias, 4 ajustes)
4. Garantia de 90 dias
5. Método AAS em 4 etapas
6. Erros comuns: depender só do Instagram / link de WhatsApp na bio sem site
7. Site x página de vendas: qual escolher
8. Sinais de que sua marca precisa de um site
9. Mitos ("site é caro", "demora meses", "preciso entender de tecnologia")
10. Nicho específico: site para artistas / psicólogos e terapeutas / gastronomia / marca pessoal
11. Por que um site passa confiança (pesquisa no Google, profissionalismo)
12. Bastidores: como um site é criado em 7 dias

## Passo a passo
1. `git -C <repo> pull`. Leia `_automacao/historico.json` e escolha o tema (pilar + ângulo novo).
2. Escreva o roteiro JSON (formatos em `_automacao/motor.py`, docstring do topo). Regras:
   - Reel: gancho forte na 1ª cena (pergunta ou dor), 4–6 cenas, termine com cena `cta`.
     Use `"trilha": N` variando 0, 1, 2. Total 25–40 s.
   - **TEMPO DE LEITURA (reclamação de clientes: Reels rápidos demais):** cena de texto com no mínimo 5 s;
     cena `lista` com 2,2 s por item e `"passo": 1.3`; `portfolio` com `"por": 5.0`; `cta` com 5,5 s; `capa_dur` 1.5.
     Regra geral: cada cena precisa dar tempo de ler o texto duas vezes, sem pressa.
   - **RODAPÉ OBRIGATÓRIO:** todo Reel leva `"rodape": "Saiba mais: clique no link da bio"`.
   - Carrossel: slide 1 = capa com promessa; último = `cta`; 5–7 slides.
   - Português do Brasil, frases curtas, tom premium, sem emojis no criativo.
3. Gere: `python3 _automacao/motor.py reel roteiro.json midia/reel-AAAA-MM-DD.mp4`
   e (turno do carrossel) `python3 _automacao/motor.py carrossel roteiro-c.json midia/carrossel-AAAA-MM-DD/`.
   Confira visualmente 3–5 quadros/slides (texto cortado, sobreposto ou ilegível → ajuste e gere de novo).
4. Commit e push dos arquivos de `midia/` para `main`. Espere o deploy do Pages concluir
   (`gh run list -R Alisson0408/aas-site -L 1`) — o arquivo fica em
   `https://aastecnologiaeditorial.com.br/midia/<arquivo>`.
5. Publique pelo vidIQ:
   - Reel: `vidiq_video_upload` com a URL pública → `vidiq_instagram_publish_reel`
     (platformAccountId acima, legenda pronta). Continue com o containerId até `PUBLISHED`.
   - Carrossel: `vidiq_upload_image` para cada slide (URL pública) → `vidiq_social_post_draft_create`
     com as imagens em ordem e a legenda → `vidiq_social_post_publish` com o revision devolvido.
6. Legenda: 1ª linha = gancho; 3–6 linhas de valor; chamada "Peça seu orçamento pelo link na bio."
   ou "Chame no WhatsApp: (19) 98952-2187."; 5–8 hashtags em português do nicho
   (#criacaodesites #sitesprofissionais #paginadevendas #webdesign #presencadigital + do tema).
7. Acrescente ao `historico.json`: data, formato, pilar, título/gancho, permalink. Commit e push.
8. Se a conexão do Instagram falhar ou expirar, não tente outro caminho: registre o erro no
   histórico e avise o dono na mensagem final que é preciso reconectar o Instagram no vidIQ.
9. Mensagem final ao dono: o que foi publicado hoje (gancho + link).

## Estratégia de conversão (objetivo principal: clique no link da bio e pedido de orçamento)
Todo post tem dois trabalhos: prender a pessoa no perfil e levá-la ao link da bio.
- **Gancho (0–2 s / capa):** dor ou desejo concreto do cliente ("Seu cliente pesquisou seu nome e não achou nada"),
  pergunta direta, número real (preço, 7 dias, 90 dias) ou contraste antes/depois. Nunca comece com o logo.
- **Retenção:** uma ideia por post; cenas curtas; revelar a resposta no fim (curiosidade aberta no início);
  no carrossel, cada slide termina pedindo o próximo.
- **Prova:** mostrar sites reais em tela de celular sempre que couber; fatos (prazo, garantia, preço) em vez de adjetivos.
- **Objeções:** alternar posts que derrubam objeções: preço, prazo, "não entendo de tecnologia", "já tenho Instagram",
  "e se der problema" (garantia), "como pago" (Pix/cartão).
- **CTA único e claro** no último quadro e na legenda: "Peça seu orçamento pelo link na bio" (ou WhatsApp).
  Variar o motivo do clique: ver o portfólio completo no site, ver preços, falar no WhatsApp.
- **Legenda:** 1ª linha = gancho que complementa o vídeo; 2–5 linhas de valor; CTA; pergunta que gere comentário
  (ex.: "Qual é o seu nicho? Comenta aí"); hashtags no fim.
- **Séries:** criar séries recorrentes que fazem a pessoa seguir para ver a próxima (ex.: "Site x Instagram",
  "Mito ou verdade", "Bastidores de um site em 7 dias", "Projetos em destaque").
- **Medir:** priorizar o que gera visitas ao perfil e cliques no link (insights do vidIQ); registrar no `aprendizado`.

## Padrão de excelência (pedido do dono: cada post melhor que o anterior)
Antes de criar:
- Leia os últimos 5 itens do `historico.json`, incluindo o campo `aprendizado`.
- Consulte o desempenho dos posts recentes com `vidiq_instagram_owner_insights`
  (alcance, retenção, salvamentos, compartilhamentos, visitas ao perfil). Identifique o que
  funcionou melhor (gancho, tema, formato, duração) e aplique hoje; evite o que performou pior.
Ao criar, o post de hoje precisa superar o anterior em pelo menos um ponto concreto
(gancho mais forte, ritmo melhor, ideia mais clara, prova mais visual, CTA mais direto)
sem repetir estrutura nem frases. Varie as combinações de cena e a ordem.
Checklist obrigatório antes de publicar (refaça se algum item falhar):
1. A capa de impacto para a rolagem (texto gigante, palavra em amarelo, site real) e o gancho fala de uma dor ou desejo real do cliente.
2. Uma única ideia central, fácil de entender sem som.
3. Nenhum texto cortado, sobreposto, pequeno demais ou com erro de português.
4. Visual premium consistente (preto, dourado, serifas), nada genérico.
5. Chamada final clara para o link da bio ou WhatsApp.
6. Só fatos reais da seção "Fatos da oferta".
7. Legenda revisada, com gancho na 1ª linha e hashtags pertinentes.
Depois de publicar, registre no histórico o campo `aprendizado`: o que foi melhorado hoje e
o que testar amanhã. Se notar uma melhoria duradoura no motor (nova cena, melhor tipografia,
animação mais fluida), pode evoluir `motor.py`, desde que teste antes e não quebre os formatos.

## Restrições
- Não altere páginas do site (index.html, style.css etc.). Só `midia/` e `_automacao/`.
- Não publique em outra conta além da indicada.
- Não publique Stories (não suportado).
