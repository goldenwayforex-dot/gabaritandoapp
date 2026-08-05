# loader.py
# Descobre automaticamente todos os bancos de questões dentro da pasta /bancos.
# Cada arquivo bancos/<nome>.py deve expor:
#   INFO      -> dict com titulo, categoria, descricao, ano
#   QUESTOES  -> lista de dicts (id, area, enunciado, opcoes, gabarito)
#
# Para adicionar uma nova trilha (ex.: OAB, INSS, PF), basta colocar um novo
# arquivo dentro de /bancos seguindo esse padrão. Nada mais precisa ser
# alterado no app.

import importlib
import pkgutil
from dataclasses import dataclass, field

import bancos


@dataclass
class Trilha:
    chave: str
    titulo: str
    categoria: str
    descricao: str
    ano: int
    questoes: list = field(default_factory=list)

    @property
    def total_questoes(self):
        return len(self.questoes)


def carregar_trilhas() -> dict:
    """Varre o pacote `bancos` e monta um dicionário {chave: Trilha}."""
    trilhas = {}
    for _, nome_modulo, is_pkg in pkgutil.iter_modules(bancos.__path__):
        if is_pkg:
            continue
        modulo = importlib.import_module(f"bancos.{nome_modulo}")
        info = getattr(modulo, "INFO", None)
        questoes = getattr(modulo, "QUESTOES", None)
        if not info or not questoes:
            continue
        trilhas[nome_modulo] = Trilha(
            chave=nome_modulo,
            titulo=info.get("titulo", nome_modulo),
            categoria=info.get("categoria", "Geral"),
            descricao=info.get("descricao", ""),
            ano=info.get("ano", ""),
            questoes=questoes,
        )
    return trilhas


def categorias_disponiveis(trilhas: dict) -> list:
    """Lista de categorias fixas (para exibir cards mesmo sem conteúdo ainda)."""
    ordem_base = ["ENEM", "OAB", "INSS", "Polícia Federal", "Prefeitura"]
    presentes = {t.categoria for t in trilhas.values()}
    extras = sorted(presentes - set(ordem_base))
    return ordem_base + extras
