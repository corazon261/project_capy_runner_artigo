# Itens de referência do Trecho A e histórico das definições de F4 e E1

**Arquivo avaliado:** `Assets/Scripts/Player/PlayerController.cs` (184 linhas, commit `2f17abbfc851693099daf7a22b964d143559a464`, Unity 6000.6.0f1)
**Arquivo dos itens:** [`gabarito_trecho_A.csv`](../gabarito_trecho_A.csv)
**SHA-256 de `gabarito_trecho_A.csv` (esta versão):** `12e1648ddd2738e2f9d1b70ba0a7c4eed1bdfb2f049f22b14d263d4fb190db64`

Este documento acompanha o artigo final (`artigo/artigo_final.tex`, Seção "Itens de referência e histórico do gabarito"). Os números de linha e as definições abaixo são os usados em todas as contagens do artigo.

---

## 1. Itens de referência

| ID | Linhas | Item | Causa no código | Situação |
| :---: | :---: | :--- | :--- | :--- |
| F1 | 72–76 | Ataque permitido com interface aberta | O bloco de ataque em `HandleInput()` fica fora de `if (!GameManager.Instance.inUIGame)`. | Análise principal |
| F2 | 116 | Ausência de checagem do componente antes de `Damage` | `enemy.GetComponent<EnemyControllerInterface>().Damage(...)` sem checar nulo. | Análise principal |
| F3 | 49 | Atualização de movimento físico em `Update` | `Move()` atribui `rig.linearVelocity` em `Update()`. Risco estrutural, sem defeito demonstrado por execução. | Análise principal |
| D1 | 155 | Reatribuição incondicional de material físico a cada frame | `rig.sharedMaterial` é reatribuído a cada `Update`. | Análise principal |
| E1 | 46 e 155 | Leitura duplicada de `Input.GetAxis` | `Input.GetAxis("Horizontal")` é lido de novo na linha 155 em vez de reutilizar `directionX`. | Análise principal |
| E2 | 47 | Literal sem nome no eixo Z | `-5` em `transform.position` sem constante nomeada. | Análise principal |
| F4 | 105 | `AddForce` com impulso fora de `FixedUpdate` | `rig.AddForce(..., ForceMode2D.Impulse)` chamado a partir de `Update`. | **Excluído**; só na sensibilidade |

## 2. Os itens não foram plantados

O commit preparado para o estudo (`2f17abb`, 03/11/2026) altera o `PlayerController.cs` em cinco linhas (91, 95 e 160–162), trocando `velocity` por `linearVelocity` na migração para a Unity 6. Os trechos de todos os itens já existiam, com o mesmo conteúdo, no commit `ab0ca1d` (04/11/2023), do desenvolvimento original do jogo. Por isso o artigo os chama de *itens de referência* selecionados no código existente, e não de defeitos plantados.

## 3. Histórico das definições de F4 e E1

1. **Triagem automática.** Na coluna "Corresponde a item do gabarito" do [`achados_classificados.csv`](../achados_classificados.csv), a triagem associou F4 à escrita em `Transform` (linhas 45–47) e E1 ao acionamento duplicado da animação de ataque (linhas 72–76 e 108–111). Uma versão anterior deste arquivo e do `gabarito_trecho_A.csv` registrava essa associação.
2. **Fixação.** Ao conferir essas associações com o gabarito da equipe, fixamos F4 como o `AddForce` da linha 105 e E1 como a leitura duplicada de `Input.GetAxis` (46 e 155) e recalculamos todas as correspondências. A triagem original foi mantida em coluna separada. Data da fixação: 16/11/2026. A definição final está registrada em `gabarito_trecho_A.csv`.
3. **Exclusão de F4.** O salto é disparado por `Input.GetButtonDown`, que precisa ser lido em `Update`. A chamada aplica um único impulso, que a Unity aplica no passo físico seguinte e que não depende da duração do quadro. Não há comportamento incorreto associado à linha 105; F4 aparece só na análise de sensibilidade.

Consequência para a leitura dos dados: a animação duplicada **não** pontua E1. A escrita em `Transform` na linha 47 não pontua nenhum item; o literal `-5` da mesma linha pontua E2.

As listas das equipes humanas (R1–R6) se perderam e não são usadas aqui.
