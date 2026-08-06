# db.py
# Persistência em SQLite para usuários e histórico de respostas.
#
# Por que isso existe: antes, os usuários cadastrados viviam só em
# st.session_state, que é isolado POR NAVEGADOR/ABA. Ou seja, quando um aluno
# se cadastrava no celular dele, esse cadastro nunca aparecia pra você (admin)
# olhando pelo seu computador — cada um tinha sua própria "memória" separada.
# Isso é o motivo dos nomes não aparecerem no painel de aprovação.
#
# Com SQLite em arquivo, todo mundo que acessa a MESMA instância do app lê e
# escreve no mesmo banco.
#
# Limitação importante: no Streamlit Community Cloud, o sistema de arquivos é
# efêmero — ele persiste enquanto o app estiver "no ar" (entre reboots comuns
# e enquanto ninguém força um redeploy), mas um redeploy do zero ou a
# recriação do container apaga o arquivo. Para persistência garantida entre
# deploys, o passo seguinte seria migrar para um banco externo (Supabase,
# Postgres, etc.). Por enquanto isso já resolve o problema de compartilhar
# dados entre diferentes pessoas usando o app ao mesmo tempo.

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "gabaritando.db"

ADMIN_PADRAO = {
    "email": "admin@gabaritandoapp.com",
    "nome": "Administrador",
    "senha": "admin",
}


def _conectar():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def inicializar_banco():
    conn = _conectar()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            email TEXT PRIMARY KEY,
            nome TEXT NOT NULL,
            senha TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'pendente',
            perfil TEXT NOT NULL DEFAULT 'aluno',
            criado_em TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS tentativas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT NOT NULL,
            trilha TEXT NOT NULL,
            trilha_titulo TEXT,
            questao_id INTEGER NOT NULL,
            area TEXT,
            subarea TEXT,
            correta INTEGER NOT NULL,
            criado_em TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.execute(
        """INSERT OR IGNORE INTO usuarios (email, nome, senha, status, perfil)
           VALUES (?, ?, ?, 'aprovado', 'admin')""",
        (ADMIN_PADRAO["email"], ADMIN_PADRAO["nome"], ADMIN_PADRAO["senha"]),
    )
    conn.commit()
    conn.close()


# ---------------------------------------------------------------------------
# USUÁRIOS
# ---------------------------------------------------------------------------
def buscar_usuario(email: str):
    conn = _conectar()
    row = conn.execute("SELECT * FROM usuarios WHERE email = ?", (email,)).fetchone()
    conn.close()
    return dict(row) if row else None


def listar_pendentes():
    conn = _conectar()
    rows = conn.execute(
        "SELECT * FROM usuarios WHERE status = 'pendente' ORDER BY criado_em"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def listar_todos():
    conn = _conectar()
    rows = conn.execute("SELECT * FROM usuarios ORDER BY criado_em DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def criar_usuario(email: str, nome: str, senha: str) -> bool:
    """Retorna False se o e-mail já existe."""
    conn = _conectar()
    try:
        conn.execute(
            """INSERT INTO usuarios (email, nome, senha, status, perfil)
               VALUES (?, ?, ?, 'pendente', 'aluno')""",
            (email, nome, senha),
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


def atualizar_status_usuario(email: str, status: str):
    conn = _conectar()
    conn.execute("UPDATE usuarios SET status = ? WHERE email = ?", (status, email))
    conn.commit()
    conn.close()


def remover_usuario(email: str):
    conn = _conectar()
    conn.execute("DELETE FROM usuarios WHERE email = ?", (email,))
    conn.commit()
    conn.close()


# ---------------------------------------------------------------------------
# TENTATIVAS (histórico de respostas, para o painel de desempenho)
# ---------------------------------------------------------------------------
def registrar_tentativa(email, trilha_chave, trilha_titulo, questao_id, area, subarea, correta):
    conn = _conectar()
    conn.execute(
        """INSERT INTO tentativas (email, trilha, trilha_titulo, questao_id, area, subarea, correta)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (email, trilha_chave, trilha_titulo, questao_id, area, subarea, int(correta)),
    )
    conn.commit()
    conn.close()


def resumo_geral(email: str):
    conn = _conectar()
    row = conn.execute(
        """SELECT COUNT(*) as total, COALESCE(SUM(correta),0) as acertos
           FROM tentativas WHERE email = ?""",
        (email,),
    ).fetchone()
    conn.close()
    return dict(row)


def desempenho_por_area(email: str):
    conn = _conectar()
    rows = conn.execute(
        """SELECT area,
                  COUNT(*) as total,
                  SUM(correta) as acertos
           FROM tentativas
           WHERE email = ? AND area IS NOT NULL AND area != ''
           GROUP BY area
           ORDER BY total DESC""",
        (email,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def desempenho_por_trilha(email: str):
    conn = _conectar()
    rows = conn.execute(
        """SELECT trilha, trilha_titulo,
                  COUNT(*) as total,
                  SUM(correta) as acertos
           FROM tentativas
           WHERE email = ?
           GROUP BY trilha
           ORDER BY total DESC""",
        (email,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def questoes_mais_erradas(email: str, limite: int = 20):
    """Última tentativa de cada questão; retorna as que estão erradas, ordenadas
    por quantas vezes já foram erradas no total."""
    conn = _conectar()
    rows = conn.execute(
        """
        SELECT trilha, questao_id, area, subarea,
               COUNT(*) as tentativas,
               SUM(CASE WHEN correta = 0 THEN 1 ELSE 0 END) as erros,
               MAX(criado_em) as ultima_tentativa
        FROM tentativas
        WHERE email = ?
        GROUP BY trilha, questao_id
        HAVING erros > 0
        ORDER BY erros DESC, ultima_tentativa DESC
        LIMIT ?
        """,
        (email, limite),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def progresso_trilha(email: str, trilha_chave: str):
    """Quantas questões distintas o usuário já respondeu numa trilha, e a taxa de acerto
    considerando a tentativa mais recente de cada questão."""
    conn = _conectar()
    rows = conn.execute(
        """
        SELECT questao_id, correta, criado_em
        FROM tentativas
        WHERE email = ? AND trilha = ?
        ORDER BY criado_em
        """,
        (email, trilha_chave),
    ).fetchall()
    conn.close()
    ultima_por_questao = {}
    for r in rows:
        ultima_por_questao[r["questao_id"]] = r["correta"]
    respondidas = len(ultima_por_questao)
    acertos = sum(1 for v in ultima_por_questao.values() if v)
    return respondidas, acertos
