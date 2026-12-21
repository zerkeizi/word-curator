---
name: curadoria-wordinario
description: Curadoria do banco de palavras do Wordinario — escrever ou revisar `definition`, `sentences` e `success` (flavor text de acerto) nas planilhas de palavras (output/top100/, output/*definitions*.xlsx), no tom do jogo. Use quando o usuário pedir definições, frases, flavor text, revisão de tom ou validação de formato dessas colunas, em pt ou en.
---

# Curadoria do Wordinario

Cada palavra da planilha é a **resposta escondida** de um puzzle. O jogador
nunca digita palpites: ele desloca letras no alfabeto até formar a palavra.
O texto que acompanha a palavra deve **recompensar e divertir**, não ensinar.
Texto de dicionário (Wiktionary) ou de notícia é justamente o que estamos
substituindo.

## Estrutura do jogo (afeta o `success`)

- O estágio N sempre usa uma palavra de **N + 2 letras**.
- O nível L tem **L + 2 estágios**. O nível 1 tem 3 estágios (3, 4 e 5 letras).
- O lançamento vai até o nível 4, então **só importam as palavras de 3 a 8 letras**.

| letras | estágio | posição na coleção |
|---|---|---|
| 3 | 1 | **sempre a abertura**, em qualquer nível |
| 4 | 2 | sempre no começo |
| 5 | 3 | final do nível 1, meio dos níveis 2 a 4 |
| 6 | 4 | final do nível 2, meio dos níveis 3 e 4 |
| 7 | 5 | final do nível 3, meio do nível 4 |
| 8 | 6 | último estágio do nível 4 **por enquanto** |

Consequência para o `success`: com 3 letras, pode falar em começo
("Estamos só esquentando!"). Da 5ª letra em diante, a palavra pode ser o
fim ou o meio da coleção, então o texto tem que funcionar nos dois casos.
**Isso vale também para 8 letras**: hoje é o último estágio, mas o jogo
terá mais estágios no futuro (decisão do usuário, 2026-12-15). Nada de
"zerou", "fim", "último episódio" ou "chegou ao topo" no `success`.
Comemorar o acerto pode; anunciar o fim do jogo não.

## Colunas

| coluna | o que é | formato |
|---|---|---|
| `word` | a resposta | minúscula, com acento |
| `variantes` | outra forma aceita (ele → ela) | opcional |
| `definition` | pista em tom de enigma | itens separados por `;` |
| `sentences` | frases com lacuna | itens separados por `;`, a palavra vira `___` |
| `success` | flavor text mostrado quando a palavra é descoberta | uma frase curta |
| `pode melhorar` | fila de revisão do usuário (`x`) | não preencha: é do usuário |
| `score` | Zipf do wordfreq (popularidade) | gerado pelo script, não editar |

## Voz

**Definição = enigma curto.** Ela descreve sem entregar a palavra, e o
jogador dá um pequeno salto para chegar nela. Referências aprovadas pelo
usuário:

- `mês`: Uma gestação humana precisa de nove.
- `ego`: Pode ser ruim quando fala alto.
- `sol`: Nossa estrela favorita.
- `dez`: Primeiro número com dois algarismos.;Faria a letra A ir parar na letra K.
  *(piada sobre a mecânica: deslocar A em 10 posições dá K. Funciona aqui,
  mas **não é o foco**: o usuário prefere piada, meme ou cultura popular.
  Use a mecânica só de vez em quando, e confira a conta.)*
- `mas`: … Geralmente é vista escrita com um i no meio. *(piada sobre a escrita)*
- `mel`: …;Comida favorita do Ursinho Pooh.
- `aço`: Liga composta de ferro e carbono.;Material utilizado na fabricação do Super-Homem.
- `mor`: … Embora eu só consiga lembrar da marca de piscina. *(comentário em 1ª pessoa)*

Padrão: um item sério e curto, depois um item de enigma, piada ou
referência de cultura popular. Pode
pular o item sério se o enigma já se sustenta sozinho.

**Frases = reconhecíveis.** Ditados, letras de música, filmes, memes,
futebol e cotidiano brasileiro, com algum toque gaúcho (tu, bah, tchê).
Referências aprovadas:

- `sol`: Eu não quero ver o ___ nascer quadrado.
- `par`: Eduardo e Mônica formam um belo ___.
- `cem`: ___ por cento vida loka!
- `paz`: ___ entre nós, guerra aos senhores.
- `dom`: É o ___ Corleone, não tem jeito.
- `seu`: Já viu aquele filme do Wes Anderson com a participação do ___ Jorge?
- `lar`: ___ doce ___.
- `mil`: As ___ e Uma Noites.
- `mau`: O lobo ___ engoliu a vovózinha?

**Seja curto.** Quando revisa sugestões, o usuário costuma cortar a segunda
piada da definição e trocar frases inventadas por referências conhecidas.
Prefira um item forte a três medianos.

**Success = significado da palavra + momento do jogo.** Referência:

- `sol` (3 letras, sempre abre a coleção): Estamos só esquentando!

**"success" é só o nome interno da coluna.** O jogador não conhece esse
nome, então não faça piada com ele (decisão do usuário, 2026-12-21: "What
this message is celebrating." saiu de `success`).

**O success não precisa conter a palavra exata** (decisão do usuário,
2026-12-15). Repetir a palavra ("Good job!" para `job`) é a saída mais
fácil, não a regra. Ela pode aparecer de outras formas:

- **outra classe gramatical ou derivada:** `arte` → Você é um verdadeiro
  artista dos teclados.; `atenção` → Atento!; `relação` → Em um
  relacionamento sério com vc...
- **conjugada:** `fazer` → Fez bonito!; `chegar` → Chegou chegando!;
  `partir` → Partiu?; `durante` → Durou nada! (trocadilho de som)
- **só por referência**, sem a palavra: `tio` → É pavê ou pacome?;
  `mel` → Bzzz bzzz!; `frio` → Brrrrrrrrrr; `cara` → Coroa!;
  `ruim` → Chuchu; `futebol` → Gol!; `segundo` → Tique-taque!;
  `eco` → ACERTOU, acertou, acertou...; `sul` → Barbaridade.
- **resposta à palavra**, como numa conversa: `você` → Eu?; `que` → Quê?!;
  `não` → Sim?; `difícil` → Não pra você.; `último` → Será o primeiro!;
  `vice` → Aqui só tem campeão!

Também vale reação em 1ª pessoa do jogo (`site` → Obrigado por acessar o
meu.), emoji (`amor` → ❤️) e onomatopeia. Use as planilhas em pt
(`output/top100/word_data_pt_top_100.xlsx`) como fonte de mais exemplos.

### Recursos de humor vistos no en len_03 (escrito pelo usuário, 2026-12-18)

Valem para qualquer idioma.

**Em inglês, prefira referências universais** (decisão do usuário,
2026-12-18). O teste: alguém no Egito, jogando em inglês como segunda
língua, entende? Prefira sucessos globais de cinema, Disney e Pixar,
música pop mundial, games, contos de fada, ciência e ditados que se
traduzem bem (Star Wars, Elsa, Michael Jackson, Pinóquio, Harry Potter,
Forrest Gump). Evite o que é só local: programas de TV dos EUA ou
do Reino Unido, esportes como NFL e beisebol, gírias regionais ("fr fr",
"no cap"), idiomas que não se traduzem e frases do metrô de Londres.
Alguns exemplos desta seção já passam do limite (`cap`, `gap`, `ask` →
You rang?). Eles ficam porque o usuário aprovou, mas não sirvam de modelo
para palavras novas.

**Na definição:**
- **A palavra fala em 1ª pessoa**, como num enigma: `dog` → Who's a good
  boy? Me.; `cat` → I have nine lives.;Curiosity kills me.; `sky` → I'm
  the limit.; `egg` → Came first and I can prove it.; `oil` → I don't mix
  with water.
- **Frase famosa sem a palavra, e sem lacuna**: `end` → Justifies the
  means.; `eye` → Wide shut.; `guy` → Nice ones finish last.; `fun` →
  Girls just want to have it.; `pay` → Crime doesn't do.
- **Dois sentidos num "X ou Y"**, um comum e um inesperado: `lot` → A
  great deal or where you park the car.; `cut` → Slice or what the
  director yells when it's over.; `key` → I can open a door or fit 88
  times in a piano.
- **Referência que o jogador decodifica**, sem citar o título: `bad` →
  Michael Jackson all in leather in a subway station.; `let` → The Beatles
  wanted to do it 'be' and Elsa finally did it 'go'.; `mad` → A hatter in
  Wonderland or a scavenger in the Wasteland.; `set` → I may sit between
  'ready' and 'go', but never on the director's chair.

**Nas frases:**
- **Meme ou piada com uma virada para o jogador**: `mom` → Yo ___ is so
  smart she solved this in one move.; `job` → Don't quit your day ___
  unless you get hired by Mr. Penguin.
- **Começo de piada pronta**: `bar` → A skeleton walks into a ___...;
  `dad` → Hi Hungry, I'm ___.
- **Espaço para o jogador completar**: `row` → Got two tickets to [your
  favourite band], front ___!

**No success:**
- **Retomar a referência da frase**: `die` (frase Die Hard) → Yippee-ki-yay!;
  `pop` (King of Pop) → HEE-HEE!; `gap` (Mind the gap) → Minded.; `tax`
  (Tax the rich) → um trecho de letra de música.
- **Citação puxada pelo objeto**: `map` → I solemnly swear... (Mapa do
  Maroto); `car` → Ka-chow!; `ask` → You rang?; `far` → Are we there yet?
- **Completar uma gíria com a palavra**: `mad` → Skills. (mad skills); `cap`
  → Fr fr. (no cap)
- **Rubrica de cena** entre `*...*` ou `[...]`: `hit` → \*Pow\*; `red` →
  \*Blushing\*; `end` → [roll the credits] ...Ops, there are more. Esse
  último também brinca com a regra de não anunciar o fim do jogo.
- **Corrigir a si mesmo para incluir todo mundo**: `man` → Manly. Or womanly.
  Or just very smart.; `sir` → Yes, ma'am! Or sir. Whoever you are.
- **Transformar o meme em elogio ao jogador**: `dog` → Ey, who's a good
  player? You are!
- **Usar o momento do jogo**: `day` → Day one, stage one!; `bus` → Next
  stop: stage two!

**Evitar:** o formato do Wiktionary (`1. (subst.) ...`), frases de notícia
ou estatística, sentidos vulgares, definições que só repetem a palavra.

**Sem repetir referências entre palavras** (decisão do usuário,
2026-12-19). A mesma música, citação ou ditado não deve aparecer em duas
palavras, nem em abas diferentes. Antes de escrever, procure nas abas prontas.

**Evite referências cristãs** (decisão do usuário, 2026-12-20): versículos,
orações, parábolas. "Give us this day our ___ bread" saiu de `daily`.

**Sem referências a marcas**, em qualquer idioma (decisão do usuário,
2026-12-18). Isso inclui slogans e nomes de produto: "Think different."
saiu de `think` por ser da Apple. Filmes, músicas, livros e personagens
continuam valendo.

## Regras de formato

- A lacuna é sempre exatamente `___` (3 underlines).
- **Plural é permitido** em `sentences` e `success`. Uma das
  poucas regras visíveis do jogo é que **não existem palavras no plural**,
  então o jogador entende sozinho que só o exemplo está no plural. "Os ___
  justificam os meios" serve para `fim`, e "Os meus sapatos são ___ que
  estão debaixo do sofá" serve para `esse`. Não troque uma frase boa só
  porque ela pede o plural. (Decisão do usuário, 2026-12-12.)
- Conjugação verbal: outra regra do jogo é que os verbos estarão sempre 
  no infinitivo. Mas para frases de success, o verbo pode estar conjugado.
- **Em inglês, só formas base como resposta** (decisão do usuário,
  2026-12-20): sem plurais, sem verbos conjugados, sem comparativos ou
  superlativos (`low` sim, `lower` não) e sem advérbios em -ly (`simple`
  sim, `simply` não). Exceções aprovadas: `people` e `later`. O final
  sozinho não decide: `water`, `player`, `family` e `early` são formas base.
- Cada frase em `sentences` tem pelo menos uma `___`.
- **A lacuna pode ficar colada em letras** quando a palavra faz parte de
  outra maior: `town` → Powerpuff Girls, ___sville is under attack!;
  `sun` → Walking on ___shine. É proposital (decisão do usuário,
  2026-12-18), então não corrija.
- Separador entre itens: `;`. Nunca use ` | `, que é o formato antigo do script.
- Palavras que são só gramaticais (que, mas, nem, pro): use o lado
  expressivo da palavra ("Quê?!", "Nem vem que não tem"), nunca a
  explicação gramatical.

## Fluxo de trabalho

1. **Ler antes de escrever.** Abra a aba pedida e releia o que o usuário já
   escreveu. As células dele são a fonte de verdade do tom e podem ter
   evoluído desde estes exemplos. Se surgir um exemplo novo e forte,
   proponha incluí-lo nesta skill.
2. **Validar** com `venv/bin/python .claude/skills/curadoria-wordinario/validate.py <arquivo.xlsx> [aba ...]`.
   O script lista problemas de formato e as células vazias.
3. **Sugerir em lote, num arquivo separado.** Gere
   `output/sugestoes_<aba>.xlsx` com as colunas `word`, as colunas
   sugeridas e `obs`. Faça lotes de 20 a 30 palavras quando o usuário
   ainda estiver calibrando o tom. Nunca sobrescreva a planilha do usuário
   sem ele pedir.
4. **Na `obs`**, marque o que exige decisão dele: palavra fraca (sugerir
   cortar), duplicada, grafia antiga, sentido trocado pelo Wiktionary.
5. **Aplicar só o que for aprovado**, preenchendo apenas as células vazias,
   a menos que ele peça para substituir.

## Arquivos

- `output/top100/word_data_pt_top_100.xlsx`: top 100 por aba, curado pelo usuário (a versão de trabalho).
- `output/top100/word_data_en_top_100.xlsx`: top 100 em inglês (3 a 8 letras). O len_03 está pronto (2026-12-18); len_04 a len_08 ainda faltam.
- `output/word_data_filtered_pt_definitions.xlsx`: lista completa com as definições do Wiktionary.
- `build_top_sheet.py` / `make top`: gera o top N. **Atenção:** a saída padrão é `output/word_data_pt_final.xlsx`, não a pasta `top100/`.
