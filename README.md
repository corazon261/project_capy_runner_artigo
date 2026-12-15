# Problemas Apontados por LLMs em Código de Gameplay: um Estudo Exploratório com Itens de Referência

Pacote de artefatos do artigo do **Squad 6**, disciplina AL0342 (Verificação e Validação), Universidade Federal do Pampa (UNIPAMPA), Campus Alegrete — RS, Brasil.

## 1. Identificação e citação

- **Autores:** Lucas Kaue Ribeiro Weber, Luiz Hermano Bernardes Martins, Gustavo Borges Arrussul Veiga, Guilherme Menhard, Mateus Estivalet Valau (UNIPAMPA).
- **Repositório:** <https://github.com/corazon261/project_capy_runner_artigo>
- **DOI (Zenodo):** [10.5281/zenodo.25216255](https://doi.org/10.5281/zenodo.25216255) (todas as versões; sempre leva à mais recente). Cada release tem também um DOI próprio, listado no registro do Zenodo.
- **Versão arquivada citada no artigo:** release `v1.2` deste repositório, DOI [10.5281/zenodo.25216851](https://doi.org/10.5281/zenodo.25216851). A partir da `v1.2`, o zip arquivado no Zenodo não inclui o projeto Unity do jogo, que fica só neste repositório do GitHub; o arquivo analisado está, com linhas numeradas, em `artefatos/prompts/prompt_trecho_A.txt`. As versões `v1.0` a `v1.1` incluem o projeto Unity e têm os mesmos dados do estudo.
- **Como citar:** ver [CITATION.cff](CITATION.cff).

## 2. O estudo

Submetemos o arquivo `Assets/Scripts/Player/PlayerController.cs` (184 linhas) do jogo *Capy Runner* a cinco execuções de quatro modelos de linguagem (Claude, ChatGPT, Gemini e DeepSeek), com o mesmo prompt, e comparamos os 402 apontamentos com seis itens de referência selecionados no código existente. O estudo mede a correspondência a esses itens e a repetição entre execuções. O plano original incluía walkthroughs de duas equipes humanas (R1–R6); as listas dessas equipes se perderam e não fazem parte do pacote nem dos resultados. O artigo relata à parte uma revisão humana individual (R7).

## 3. Conteúdo

| Caminho | O que é |
| :--- | :--- |
| [artigo/](artigo/) | Manuscrito em LaTeX (`artigo_final.tex`, modelo `acmart`) e `referencias.bib`. |
| [dados_ia_geracoes.csv](dados_ia_geracoes.csv) | Respostas brutas das 20 execuções: 402 apontamentos (modelo, execução, linhas, categoria declarada, descrição). O identificador `IA-NNN` do artigo é o número da linha de dados (1 = primeira linha após o cabeçalho). |
| [achados_classificados.csv](achados_classificados.csv) | Os mesmos 402 apontamentos, na mesma ordem, com a triagem automática (correspondência proposta, método do código e rótulo: item do gabarito, válido ou discutível, falso positivo). |
| [gabarito_trecho_A.csv](gabarito_trecho_A.csv) | Os sete itens de referência (seis na análise principal; F4 excluído, só na sensibilidade). |
| [artefatos/prompts/prompt_trecho_A.txt](artefatos/prompts/prompt_trecho_A.txt) | Prompt enviado nas 20 execuções (SHA-256 `105ae36f…bfa660f`). |
| [artefatos/roteiro/roteiro_revisao_humana.pdf](artefatos/roteiro/roteiro_revisao_humana.pdf) | Roteiro entregue aos revisores humanos (escopo, passos de inspeção, agenda da reunião, taxonomia e formato de registro). A taxonomia é a mesma do prompt. |
| [artefatos/revisao_R7/revisao_R7.md](artefatos/revisao_R7/revisao_R7.md) | Respostas da revisão individual R7, transcritas sem o nome do revisor. |
| [artefatos/controle/](artefatos/controle/) | Trecho de controle (`Coin.cs`) e respostas dos quatro modelos a ele (`respostas_teste_controle.csv`). |
| [artefatos/classificacao/](artefatos/classificacao/) | Planilhas cegas preparadas para uma dupla classificação humana (avaliadores A e B, 140 pares item–execução) e planilha de consolidação com kappa de Cohen. A dupla classificação **não foi feita**; as planilhas ficam como instrumento para replicação. |
| [artefatos/componentes_BC/](artefatos/componentes_BC/) | Extensão exploratória **não analisada no artigo**: 40 execuções sobre os Componentes B (coleta de itens) e C (inimigo), feitas em 24/11/2026. |
| [scripts/calcular_medidas.py](scripts/calcular_medidas.py) | Recalcula as tabelas numéricas do artigo a partir de `achados_classificados.csv`. |
| [scripts/gerar_planilhas_classificacao.py](scripts/gerar_planilhas_classificacao.py) | Gera as planilhas de `artefatos/classificacao/`. |
| [docs/GABARITO_E_REDEFINICOES.md](docs/GABARITO_E_REDEFINICOES.md) | Histórico das definições de F4 e E1, exclusão de F4 e evidência de que os itens não foram plantados. |
| [docs/DECLARACAO_IA.md](docs/DECLARACAO_IA.md) | Declaração de uso de IA: modelos avaliados, triagem e ferramentas de apoio, com datas. |
| [docs/CHECKLIST_LLM.md](docs/CHECKLIST_LLM.md) | Checklist de relato de estudo com LLM: as oito diretrizes de Baltes et al. (llm-guidelines.org) aplicadas ao estudo, com a situação de cada item. |
| [docs/AUTORIZACAO_TERAS_STUDIO_assinada.pdf](docs/AUTORIZACAO_TERAS_STUDIO_assinada.pdf) | Autorização da Teras Studio para uso e publicação do código (versão em texto: [`.md`](docs/AUTORIZACAO_TERAS_STUDIO.md)). |
| `Assets/`, `Packages/`, `ProjectSettings/`, `UIElementsSchema/` | Projeto Unity do jogo (todos os direitos reservados; ver seção 7). Disponível só no GitHub, fora do zip arquivado no Zenodo a partir da `v1.2`. |

## 4. Requisitos

- Python 3.9 ou superior. `calcular_medidas.py` usa só a biblioteca padrão; `gerar_planilhas_classificacao.py` requer `openpyxl` (`pip install openpyxl`).
- Opcional: Unity `6000.6.0f1` para abrir o projeto do jogo (não é necessário para reproduzir as tabelas).
- Para compilar o artigo: LaTeX com a classe `acmart` (por exemplo, Overleaf).

## 5. Como reproduzir

Na raiz do repositório:

```
python scripts/calcular_medidas.py achados_classificados.csv
```

O script imprime, em ordem, todas as tabelas listadas na seção 6. Com `--registros`, lista também quais apontamentos (`IA-NNN`) pontuam cada item em cada execução. O cabeçalho do script descreve o critério de correspondência (sobreposição de linhas e mesma causa) e como ele parte da triagem registrada no CSV.

Para regenerar as planilhas de classificação:

```
python scripts/gerar_planilhas_classificacao.py dados_ia_geracoes.csv
```

## 6. Mapa: de onde vem cada tabela do artigo

| Tabela do artigo | Origem |
| :--- | :--- |
| Taxonomia de problemas | `artefatos/prompts/prompt_trecho_A.txt` e `artefatos/roteiro/roteiro_revisao_humana.pdf` |
| Itens de referência | `gabarito_trecho_A.csv`; histórico em `docs/GABARITO_E_REDEFINICOES.md` |
| Condições de IA | `docs/DECLARACAO_IA.md`; colunas `Modelo` e `Execução` dos CSVs |
| Apontamentos por execução | `calcular_medidas.py`, bloco "Apontamentos por execução" |
| Correspondência com os seis itens | `calcular_medidas.py`, bloco "Correspondência por item" |
| Exemplos de apontamentos e decisão de correspondência | Linhas correspondentes de `achados_classificados.csv` (IA-015, IA-084, IA-158, IA-160, IA-189, IA-244, IA-268, IA-302); as decisões saem de `calcular_medidas.py --registros` |
| Itens correspondentes por execução | `calcular_medidas.py`, bloco "Itens por execução" |
| Figura: itens apontados em cada execução | Mesmos dados do bloco "Itens por execução" de `calcular_medidas.py`, desenhados em TikZ no próprio `.tex` |
| Figura: apontamentos × itens cobertos por execução; razão apontamentos/par | Colunas "Apont." e "Itens" do bloco "Itens por execução"; a razão divide o total do bloco "Apontamentos por execução" pelo total de pares da correspondência |
| União e interseção | `calcular_medidas.py`, linhas "união / em todas" do bloco "Itens por execução" |
| Apontamentos por categoria declarada | `calcular_medidas.py`, bloco "Apontamentos por categoria declarada" |
| Rótulos da triagem automática | `calcular_medidas.py`, bloco "Rótulos da triagem automática" |
| Motivos dos falsos positivos | `calcular_medidas.py`, bloco "Motivos anotados nos falsos positivos da triagem" (coluna `Detalhe` do CSV) |
| Teste de controle (texto da Seção de resultados) | `artefatos/controle/respostas_teste_controle.csv` |
| Kappa de Fleiss entre execuções | `calcular_medidas.py`, bloco "Kappa de Fleiss" (duas implementações da fórmula) |
| Casos de fronteira (IA-010, IA-019, IA-040, IA-360, IA-361…) | Linhas correspondentes de `achados_classificados.csv` |
| Sensibilidade | `calcular_medidas.py`, bloco "Sensibilidade" |
| Achados da revisão R7 | `artefatos/revisao_R7/revisao_R7.md`, tabela do Componente A |

## 7. Licença e autorização

Ver [LICENSE](LICENSE).

- **Jogo *Capy Runner*** (`Assets/`, `Packages/`, `ProjectSettings/`, `UIElementsSchema/`): © Teras Studio, todos os direitos reservados. Está aqui só para fins acadêmicos e de reprodutibilidade, nos termos da [autorização assinada](docs/AUTORIZACAO_TERAS_STUDIO_assinada.pdf). Não está sob licença livre.
- **Scripts de análise** (`scripts/`): MIT.
- **Dados, documentos e artigo**: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.pt-br).

Nenhum arquivo do pacote contém dados identificáveis de participantes: os revisores humanos aparecem apenas pelos códigos R1–R7.
