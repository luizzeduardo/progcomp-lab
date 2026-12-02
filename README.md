# Guia PCUFF

Guia de Estudos da Equipe de Programação Competitiva da UFF, agora uma aplicação Flask. São 17 tópicos de algoritmos, matemática e estruturas de dados, com explicação, código em C++ testado e problemas para praticar. Quem tem conta marca o status de cada tópico e problema, acompanha a própria atividade num gráfico e sugere problemas, que o admin aprova.

- Aplicação: https://luizzeduardo.pythonanywhere.com
- Código: https://github.com/luizzeduardo/progcomp-lab

## Grupo

Trabalho individual, como o Trabalho 1 (com autorização do professor).

| Integrante | Tarefas |
|---|---|
| Luiz Eduardo | Todas: banco de dados e models, rotas e formulários, templates, log, testes, conteúdo e deploy |

## Organização

```
app/                    a aplicação (pacote Python)
  __init__.py           create_app(): junta configuração, extensões, blueprints, log, erros, filtros e comandos
  config.py             configurações; lê o .env (SECRET_KEY, DATABASE_URL, LOG_NIVEL)
  extensoes.py          SQLAlchemy, Flask-Login e proteção CSRF
  log.py                log em arquivo e uma linha por requisição
  erros.py              páginas de erro 400, 403, 404 e 500
  filtros.py            filtros do Jinja: `trecho` vira código; datas no horário de Brasília
  tempo.py              o banco guarda UTC; a tela mostra Brasília
  comandos.py           flask iniciar-banco e flask criar-admin
  modelos/              um arquivo por model
  formularios/          forms do Flask-WTF
  servicos/             carregar o conteúdo de dados/, trocar status (e registrar a troca), montar o gráfico de atividade, limitar as tentativas de login e apagar contas
  rotas/                um blueprint por área: principal, contas, progresso, problemas, admin
  dados/                conteúdo inicial: topicos.json (seções, tópicos, subtópicos, trilha) e problemas.json
  templates/
    base.html           layout de todas as páginas (menu, mensagens, scripts)
    pagina-estreita.html  layout das páginas de formulário numa coluna (entrar, criar conta, senha, apagar conta)
    inicio.html         página inicial
    topico.html         layout dos tópicos: cabeçalho, sumário, problemas, referências e trilha
    topicos/            o texto de cada tópico (17 arquivos), cada um estendendo topico.html
    contas/             entrar, criar conta e Minha conta (nome, senha e apagar a conta)
    problemas/          sugerir um problema
    admin/              sugestões pendentes
    erro.html           página de erro
    componentes/        pedaços reutilizados: menu, cards, trilha, lista de problemas, seu progresso...
  static/
    estilos.css         junta o Bootstrap e o CSS de cada componente
    base/               cores da marca e dos status, estilos gerais, template html`` do JS e o que as figuras compartilham (estilo, leitura dos pontos e arraste)
    componentes/        uma pasta por componente, com o CSS e, quando tem comportamento, o JS
    servicos/           tema claro/escuro e rolagem até a âncora da URL
    dados/icones.js     ícones (Bootstrap Icons)
    vendor/bootstrap/
tests/                  testes com pytest (páginas, contas, progresso, gráfico, sugestões, comandos e log)
.env.example            modelo do .env
requirements.txt        dependências
```

`instance/` (o banco SQLite) e `logs/` são criados na primeira execução e ficam fora do git.

Os componentes que mostram dados do banco são templates Jinja (`templates/componentes/`). Os que têm comportamento no navegador são Web Components em JS (`static/componentes/`): `<pcuff-codigo>` (botão Copiar), `<pcuff-grafo>` (figura com BFS animada e vértices que se arrastam), `<pcuff-voronoi>` (diagrama de Voronoi que se refaz enquanto os pontos são arrastados), `<pcuff-sumario>`, `<pcuff-busca-topicos>`, `<pcuff-status>` (salva o status sem recarregar) e `<pcuff-atividade>` (balão com os avanços de cada dia).

### Models

| Model | Guarda |
|---|---|
| `Usuario` | nome, e-mail, senha (só o hash) e se é admin |
| `Secao` | as três áreas do menu |
| `Topico` | título, resumo, ícone, palavras-chave da busca, seção e posição na trilha |
| `Subtopico` | as partes de um tópico que a busca acha (Kadane, Knapsack...), com a âncora da seção na página |
| `Problema` | os problemas de "Para praticar": os da equipe e os sugeridos (pendente, aprovado ou recusado) |
| `StatusTopico`, `StatusProblema` | o status atual de cada pessoa em cada tópico e em cada problema |
| `MudancaStatus` | cada troca de status, com data e hora; o gráfico de atividade conta as que são avanço: problema resolvido e tópico marcado como praticando ou concluído |
| `TentativaLogin` | cada senha errada, com o e-mail e a hora: 5 em 15 minutos bloqueiam o login daquele e-mail; entrar com a senha certa apaga as falhas do e-mail |

### Rotas

| Rota | O que faz |
|---|---|
| `GET /` | página inicial: cards por seção, trilha e, para quem entrou, o seu progresso |
| `GET /topicos/<slug>` | um tópico |
| `GET, POST /cadastro` | criar conta |
| `GET, POST /entrar` | entrar |
| `POST /sair` | sair |
| `GET, POST /conta` | Minha conta: mudar o nome |
| `GET, POST /conta/senha` | trocar a senha (pede a atual) |
| `GET, POST /conta/apagar` | apagar a conta (pede a senha) |
| `POST /topicos/<slug>/status` | trocar o status de um tópico |
| `POST /problemas/<id>/status` | trocar o status de um problema |
| `GET, POST /problemas/sugerir` | sugerir um problema e ver as próprias sugestões |
| `GET /admin/sugestoes` | sugestões pendentes (só admin) |
| `POST /admin/sugestoes/<id>/aprovar` | aprovar |
| `POST /admin/sugestoes/<id>/recusar` | recusar |

### Formulários

`FormCadastro`, `FormEntrar`, `FormNome`, `FormTrocarSenha` e `FormApagarConta` (contas), `FormSugestao` (tópico, nome, link http/https e observação) e `FormStatus` (só aceita as opções de status do model).

### Log

Fica em `logs/guia-pcuff.log` (até 1 MB, mais 3 arquivos antigos) e também sai no terminal. O nível vem do `.env`:

- `DEBUG`: cada requisição (método, caminho, status, tempo e usuário) e os erros de formulário.
- `INFO`: cadastro, login, logout, troca de nome e de senha, conta apagada, troca de status, sugestão, aprovação, recusa e carga do banco.
- `WARNING`: login que falhou, login bloqueado, senha errada ao trocar a senha ou apagar a conta e acesso negado.
- `ERROR`: exceções, com o traceback.

```
2026-12-01 14:30:12,481 INFO app.servicos.progresso: status: usuario=3 problema=42 tentando -> resolvido
```

## Guia do usuário

**Sem conta**

- Use o menu (uma lista por área) ou os cards da página inicial. A busca filtra os tópicos enquanto você digita, com ou sem acento, em português ou inglês. Ela também acha as partes de cada tópico: buscando "kadane", o card de Dynamic Programming mostra um link direto para a seção de Kadane.
- A trilha sugere uma ordem de estudo. No fim de cada tópico há links para a etapa anterior e a próxima.
- Em cada tópico: o sumário acompanha a rolagem, os códigos têm o botão Copiar e, nas figuras de grafo, dá para arrastar os vértices.
- O botão com a lua (ou o sol) troca entre o tema claro e o escuro.

**Com conta** (Entrar -> Crie uma)

- Depois de 5 senhas erradas em 15 minutos, o login daquele e-mail fica bloqueado por até 15 minutos. A tela diz quanto falta.
- Em **Minha conta** (no menu com o seu nome), mude o seu nome, troque a senha (digitando a atual e a nova duas vezes) ou apague a conta. Apagar pede a senha e apaga o seu progresso; os problemas que você sugeriu e já foram aprovados continuam no guia, sem o seu nome. Errar a senha nessas telas conta no mesmo limite do login.
- No topo de cada tópico, escolha o seu status: Não comecei, Lendo, Praticando ou Concluído. Em "Para praticar", escolha o status de cada problema: Não tentei, Tentando, Resolvido ou Revisar. O status é salvo na hora.
- Na página inicial, os cards e a trilha mostram o seu status em cada tópico.
- Na página inicial, logo depois de "Sobre o projeto", fica **Seu progresso** (o item Meu progresso, no menu com o seu nome, leva até lá): os totais por status, o gráfico de atividade dos últimos 12 meses e as últimas trocas. Cada quadrado do gráfico é um dia: passe o mouse (ou, com o foco no gráfico, use as setas) para ver quantos problemas você resolveu e quantos tópicos marcou como praticando ou concluído. Só você vê esta parte.
- Em **Sugerir problema**, escolha o tópico e mande o nome e o link. A sugestão fica pendente até o admin aprovar, e a situação aparece em "Suas sugestões".

**Admin**

- Em **Sugestões pendentes** (com um contador no menu), aprove ou recuse cada sugestão. Aprovado, o problema aparece no tópico com o nome de quem sugeriu. O que o próprio admin sugere entra direto.

## Como rodar

Precisa de Python 3.11 ou mais novo.

```bash
python3 -m venv .venv
source .venv/bin/activate   # no Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env        # troque a SECRET_KEY
flask iniciar-banco         # cria as tabelas e carrega tópicos e problemas
flask criar-admin           # pede nome, e-mail e senha
flask run --debug
```

Para os testes: `pip install pytest` e depois `pytest`.

Para adicionar um tópico, coloque-o em `app/dados/topicos.json` (com os subtópicos: âncora e título de cada seção que a busca deve achar), crie `app/templates/topicos/<slug>.html` estendendo `topico.html` e rode `flask iniciar-banco` de novo. O comando atualiza o conteúdo sem mexer em contas, status ou sugestões. Os problemas da equipe ficam em `app/dados/problemas.json`.

## Deploy no PythonAnywhere

1. Num console Bash:
   ```bash
   git clone https://github.com/luizzeduardo/progcomp-lab.git guia-pcuff
   cd guia-pcuff
   mkvirtualenv --python=/usr/bin/python3.13 guia-pcuff
   pip install -r requirements.txt
   cp .env.example .env      # nova SECRET_KEY e COOKIE_SEGURO=1
   flask iniciar-banco
   flask criar-admin
   ```
   O repositório é privado: no `git clone`, o GitHub pede o usuário e, no lugar da senha, um token de acesso (GitHub -> Settings -> Developer settings -> Personal access tokens).
2. Na aba Web, crie o app em *Add a new web app* -> *Manual configuration* -> Python 3.13. Configure:
   - *Virtualenv*: `guia-pcuff`.
   - *Static files*: URL `/static/` e pasta `/home/USUARIO/guia-pcuff/app/static`.
   - Ligue *Force HTTPS*.
   - No arquivo WSGI, deixe só:
     ```python
     import sys

     caminho = "/home/USUARIO/guia-pcuff"
     if caminho not in sys.path:
         sys.path.insert(0, caminho)

     from app import create_app

     application = create_app()
     ```
3. Clique em *Reload*. Para atualizar depois: `git pull`, `flask iniciar-banco` (se o conteúdo mudou) e *Reload*.

Na conta gratuita, o app para depois de um mês sem renovação: é preciso clicar em *Run until 1 month from today* na aba Web.

## Créditos

Conteúdo baseado no [cp-algorithms](https://cp-algorithms.com) (CC BY-SA 4.0) e no [USACO Guide](https://usaco.guide). Ícones do [Bootstrap Icons](https://icons.getbootstrap.com) (MIT).
