# Revisão humana individual R7

Transcrição do documento entregue pelo revisor R7 com suas respostas ao [roteiro de revisão humana](../roteiro/roteiro_revisao_humana.pdf). O texto é o original, sem correções; apenas o nome do revisor foi retirado (arquivo e metadados), conforme a regra de não publicar dados identificáveis de participantes. O artigo usa a tabela do Componente A (Tabela R7, J1–J7, na mesma ordem). As tabelas dos Componentes B e C ficam fora do artigo.

Componente A — Movimentação e física do personagem (PlayerController.cs)

No Update() pega os inputs e faz a física, normalmente separa a física no FixedUpdate(). Do jeito que está (aplicando o linearVelocity no Rig) não multiplicar por time.deltatime ou time.fixeddeltatime não vai gerar inconstância conforme o FPS, mas eu iria sugerir deixar o update para inputs e afins e passaria a aplicação de movimento e força no Rigibody2D para o FixedUpdate() – Isso seria uma melhoria estrutural ou caso no teste efetivo perceba alguma inconstância.

Tabela de saída — Componente A

| Linha inicial | Linha final | Categoria | Descrição detalhada do problema (em uma frase) |
|---|---|---|---|
| 34 | 40 | F2 | No Start() o script recebe componentes necessários sem validar as referências, então um componente ausente pode causar erro quando for usado. |
| 56 | 66 | F2 | O fluxo de input usa GameManager.Instance e UIManager.Instance sem validar se os singletons estão disponíveis na cena. |
| 43 | 76 | F3 | O estado de UI bloqueia o pulo, mas não bloqueia de forma centralizada o movimento e o ataque do jogador. |
| 120 | 140 | F1 | O ângulo do chão é calculado sempre pela normal do raio central, mesmo quando o apoio foi detectado apenas por um raio lateral. |
| 165 | 181 | F1 | A colisão com Ground, Box ou Harmable redefinem isJumping sem confirmar aterrissagem; isso só pode permitir um novo pulo antes do pouso se o Ground Check também detectar uma superfície pulável. |
| 72 | 76 | E1 | O gatilho da animação de ataque também é acionado dentro de Attack() nas linhas 108–111, duplicando a chamada no fluxo do golpe. |
| 112 | 117 | F2 | O ataque chama Damage() no collider detectado sem validar se ele contém EnemyControllerInterface. |

Minhas ‘sugestões’ de refatoração:

- Referências de componentes sem validação - linhas 34–40 - Sugestão:
- validar as dependências no Awake() e apresentar uma mensagem clara (fazer um trygetcomponent, se não tiver dar um Debug.LogError e desativar ou impedir que prossiga);
- considerar [RequireComponent] para os componentes que obrigatoriamente devem estar no mesmo GameObject (isso não adiciona automaticamente se o script já estiver no objeto);
- conferir o prefab antes de concluir que a falha ocorre em jogo propriamente dito;
- analisar se faz sentido adicionar o componente faltante caso não encontre, lembrando de validar as configurações, segurança e dependências que precisam para o componente;
- Singletons usados sem validação - linhas 56–66 - Sugestão:
- documentar e garantir a presença desses objetos em todas as cenas do jogador ou tratar explicitamente a ausência;
- adicionar no Start() validação dos singletons e tratar caso null;
- A UI não bloqueia todo o input - linhas 43–76 - Sugestão:
- o bloqueio por inUIGame envolve ali o pulo, mas Move() continua sendo chamado no Update() e o tratamento de ataque fica fora dessa condição (pode haver algum motivo para isso). O estado de UI não bloqueia de forma centralizada todas as ações do jogador, seria interessante definir uma única regra para os comandos permitidos durante cada estado de UI;
- se o movimento for bloqueado, definir também o que deve acontecer com a velocidade atual. Não conferi as cenas, mas poderá conferir quais pausam o tempo e quais precisam aceitar interação;
- Normal do chão depende apenas do raio central - linhas 120–140 - Sugestão:
- o jogador é considerado apoiado quando qualquer raio detecta chão, mas a inclinação é calculada somente pela normal do raio central; se apenas um raio lateral acertar, a rampa pode não ser reconhecida corretamente.
- Talvez calcular a inclinação usando um hit válido, seja central ou lateral, ou os contatos do Rigidbody2D, mas precisaria validar o comportamento em rampas e perto das bordas para confirmar;
- Contato lateral pode liberar o próximo pulo - linhas 165–181 - Sugestão:
- isJumping é redefinido como false ao colidir com objetos classificados como Ground, Box ou Harmable, sem confirmar aterrissagem se o contato foi por cima. só isso não libera o pulo: HandleInput() também exige isOnJumpable == true (linha 58). O risco aparece se depois de um contato lateral (no lado de uma box ou lateral da plataforma) um raio do Ground Check ainda detectar uma superfície pulável, tipo, devido ao alcance configurado no DistanceToGround, então precisaria confirmar esse caso nas fases; se por acaso permitir pulo antes de aterrissar não for o desejado pro jogo poderia liberar o estado somente após um contato de apoio válido alinhado as máscaras do Ground Check;
- Animação de ataque chamada em dois pontos - linhas 72–76 e 108–111 - Sugestão:
- centralizar o gatilho em um único método para evitar repetição e deixar o fluxo mais fácil de manter;
- Componente do collider detectado não validado - linhas 112–117 - Sugestão:
- precisaria validar se o componente existe antes de chamar o método; se collider e componente (script) ficarem em objetos diferentes por exemplo, seria ideal padronizar a hierarquia ou ajustar o get (casa seja em um pai ou filho); teria que conferir os prefabs dos inimigos;
Componente B — Coletáveis e inventário (Chave.cs, Inventory.cs, Item.cs)

Eu olhei o Chave.cs (mesmo não sendo mencionado, fui por curiosidade mesmo) e vi que ele reage ao trigger do jogador, podendo tocar um áudio, e se tiver um gameObject vinculado no OpenDoor ele chama uma função (que marca no objeto hasKey = true, o que entendi que avisa uma porta por EntrarSair.GetKey(). então é destruída da cena. O Inventory.cs contém um array da classe Item do Item.cs, mas não implementa operação de coleta ou atualização. O que constatei é que o fluxo da chave libera uma porta vinculada, destrói o objeto e não atualiza Inventory.Items.

Tabela de saída — Componente B

| Linha inicial | Linha final | Categoria | Descrição detalhada do problema (em uma frase) |
|---|---|---|---|
| 22 | 24 | F2 | A chave verifica se OpenDoor existe, mas não valida se esse objeto contém EntrarSair antes de chamar GetKey(). |
| 13 | 28 | O | O fluxo de coleta da chave libera a porta e destrói o objeto, mas não atualiza Inventory.Items, caso a chave deva contar como item coletado. |
| 5 | 10 | F4 | Item não está marcada como serializável, impedindo configurar seus dados como elementos do array pelo Inspector, se esse for o uso pretendido. |

Minhas ‘sugestões’ de refatoração:

- Componente da porta não validado - Chave.cs, linhas 22–24 - Sugestão:
- validar o componente e emitir uma mensagem de configuração clara quando faltar; precisaria conferir as referências nos prefabs/objetos da chave e da porta.
- Coleta não atualiza o inventário — Chave.cs, linhas 13–28 e Inventory.cs, linhas 5–9 - Sugestão:
- Nos scripts que analisei a coleta da chave avisa uma porta se existir e sempre destrói a chave, mas não adiciona um item a Inventory.Items; engraçado que isso contraria o resultado esperado lá do roteiro se a chave tiver mesmo que incrementar o inventário;
- acho que se o comportamento desejado for envolver o inventário, podia criar uma operação explícita de coleta no inventário, atualizar a UI correspondente e definir se terá chaves únicas, se terá contagem e afins; se a chave servir apenas para a porta mesmo e simples assim, registrar essa intenção e desconsiderar como bug.
- Item não está serializável - Item.cs, linhas 5–10 - Sugestão:
- a classe item não tem [System.Serializable], então seus campos não podem ser serializados como elementos editáveis de Inventory.Items pelo Inspector; se o array deve ser configurado no Inspector, tornar Item serializável; se as definições forem reutilizadas entre cenas, avaliar ScriptableObject; aí para isso teria que confirmar como os dados são consumidos antes de definir;
Componente C — Controle de inimigos e patrulha (GraxaimController.cs)

Leitura do componente

O Graxaim busca o jogador ao iniciar, aproxima-se quando ele está dentro de FocalDistance e ativa o estado de ataque quando entra em AttackDistance. Não achei nenhuma lógica de patrulha. Quando o código deixa de chamar Move(), não zera explicitamente a velocidade horizontal que já estava no Rigidbody.

Tabela de saída — Componente C

| Linha inicial | Linha final | Categoria | Descrição detalhada do problema (em uma frase) |
|---|---|---|---|
| 27 | 27 | F2 | No Start() busca o transform do jogador encontrado pela tag sem tratar o caso da busca não retornar um objeto. |
| 32 | 52 | F3 | Ao deixar de perseguir ou ao entrar em ataque, o controlador não zera explicitamente a velocidade horizontal anterior. |
| 112 | 116 | F2 | GiveDamage() procura o jogador e acessa PlayerStatus sem validar se as referências foram encontradas. |
| 32 | 53 | O | O controlador implementa perseguição por proximidade, mas não contém patrulha, caso patrulhar seja requisito do jogo. |

Minhas ‘sugestões’ de refatoração:

- Jogador acessado sem validação - linha 27 - Sugestão:
- Se não houver objeto com tag Player, o acesso a .transform falha durante Start() o ideal seria validar a busca e informar claramente a dependência ausente; se o player tiver um singleton o ideal seria buscar por ele;
- Velocidade não zerada ao sair da perseguição/entrar em ataque - linhas 32–52 - Sugestão:
- definir explicitamente a velocidade ao sair do movimento e poderia modelar os estados de perseguição, ataque e ociosidade de forma que cada transição/estado determine a velocidade desejada;
- Método de dano também depende de referências válidas - linhas 112–116 - Sugestão:
- validar o jogador e se existe o componente antes de aplicar dano, especialmente se a chamada vier de evento de animação; precisaria confirmar a configuração do evento e a hierarquia do jogador no caso;
- Patrulha descrita no roteiro não aparece no controlador - linhas 32–53 - Sugestão:
- o que vi que faz é uma perseguição por proximidade, sem pontos ou limites de patrulha. nesse caso, se patrulhar fizer parte do design, teria que implementar um estado de patrulha e as transições para perseguição/ataque; se de fato não for ter patrulha aí seria reanalisar o roteiro.
