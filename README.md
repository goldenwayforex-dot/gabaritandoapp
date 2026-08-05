# Gabaritando App

App de estudos gamificado para concursos públicos, OAB, ENEM e afins, feito em Streamlit.

## Como rodar

```bash
pip install -r requirements.txt
streamlit run app.py
```

Login padrão do administrador: `admin@gabaritandoapp.com` / senha `admin`.

## Estrutura

```
app.py              -> app principal (login, gamificação, telas)
loader.py           -> descobre automaticamente as trilhas dentro de /bancos
bancos/
  enem_2025_azul.py -> prova ENEM 2025 (Caderno Azul), 90 questões com gabarito
```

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

## Próximos passos sugeridos

- Trocar o banco de usuários em memória (`st.session_state`) por um banco
  persistente (ex.: SQLite ou Supabase) para não perder cadastros a cada
  reinício do servidor.
- Adicionar filtro por área/matéria dentro de cada trilha.
- Registrar histórico de tentativas por aluno para gerar relatório de evolução.
