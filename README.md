# Gabaritando App

App de estudos gamificado para concursos públicos, OAB, ENEM e afins, feito em Streamlit.

## Como rodar

```bash
pip install -r requirements.txt
streamlit run app.py
```

Login padrão do administrador: `admin@gabaritandoapp.com` / senha `admin`.

⚠️ **Troque essa senha antes de divulgar o app**, editando `ADMIN_PADRAO` em `db.py`
— hoje ela fica em texto puro no código-fonte.

## Estrutura

```
app.py               -> app principal (login, gamificação, trilhas, desempenho)
db.py                -> persistência em SQLite (usuários + histórico de respostas)
loader.py             -> descobre automaticamente as trilhas dentro de /bancos
bancos/
  enem_2025_azul.py  -> prova ENEM 2025 (Caderno Azul), 90 questões com gabarito
assets/
  logo.png           -> logo completa (mascote + wordmark), fundo transparente
  mascote.png        -> só o mascote (usado como ícone/favicon/marca d'água)
.streamlit/
  config.toml        -> tema escuro + dourado fixo do app
gabaritando.db        -> criado automaticamente na primeira execução (não versionar)
```

## Persistência de dados — leia isso

O app usa **SQLite** (`gabaritando.db`) para usuários e histórico de respostas.
Isso resolve o problema de dados isolados por navegador/sessão que existia antes.

**Limitação no Streamlit Community Cloud:** o sistema de arquivos é efêmero.
O banco persiste enquanto o app estiver "no ar" (entre reboots normais), mas um
redeploy do zero ou a recriação do container apaga o arquivo. Para persistência
garantida entre deploys — importante antes de divulgar pra muita gente — o
próximo passo é migrar `db.py` para um banco externo (Supabase, Postgres,
Turso, etc.), mantendo a mesma interface de funções.

## Como adicionar uma nova trilha (ex.: OAB, INSS, PF, Prefeitura)

Basta me enviar o conteúdo da prova (PDF, gabarito, etc.) que eu transformo em
um novo arquivo dentro de `bancos/`, seguindo este formato — e ele aparece
automaticamente na tela inicial, sem precisar tocar em `app.py`:

```python
# bancos/oab_2025.py
INFO = {
    "titulo": "OAB 2025 - 1ª Fase",
    "categoria": "OAB",          # usado para agrupar os cards na home
    "descricao": "Direito Constitucional, Civil, Penal e Ética",
    "ano": 2025,
}

QUESTOES = [
    {
        "id": 1,
        "area": "Direito Constitucional",
        "enunciado": "Texto da questão...\n\n**Pergunta:** ...",
        "opcoes": {"A": "...", "B": "...", "C": "...", "D": "..."},
        "gabarito": "B",
    },
    # ...
]
```

Categorias já previstas na tela inicial: `ENEM`, `OAB`, `INSS`,
`Polícia Federal`, `Prefeitura`. Qualquer outra categoria enviada também
aparece automaticamente, em um card extra.

## Painel de desempenho

Cada resposta é registrada no banco (trilha, questão, área, acerto/erro).
A partir disso, a tela "📊 Meu desempenho" mostra:
- Métricas gerais (questões respondidas, acertos, taxa de acerto).
- Gráfico de acerto por área do conhecimento.
- Lista das questões que mais derrubaram o aluno.
- Botão para gerar uma **prova de reforço**: uma trilha extra montada só com
  as questões que o aluno mais errou, para revisão focada.

## Próximos passos sugeridos

- Migrar `db.py` para um banco externo antes de divulgar o app amplamente
  (ver seção de persistência acima).
- Tirar a senha do admin do código-fonte (usar `st.secrets`).
- Adicionar filtro por área/matéria dentro de cada trilha.
- Exportar o relatório de desempenho em PDF.

