import streamlit as st
import base64
from pathlib import Path
from loader import carregar_trilhas, categorias_disponiveis
import db

# =============================================================================
# CONFIGURAÇÃO DA PÁGINA
# =============================================================================
ASSETS_DIR = Path(__file__).parent / "assets"


def _img_base64(caminho: Path) -> str:
    """Lê um arquivo de imagem local e devolve como string base64 (para embutir em HTML)."""
    try:
        return base64.b64encode(caminho.read_bytes()).decode()
    except FileNotFoundError:
        return ""


LOGO_B64 = _img_base64(ASSETS_DIR / "logo.png")
MASCOTE_B64 = _img_base64(ASSETS_DIR / "mascote.png")

st.set_page_config(
    page_title="Gabaritando App | Aprovação Gamificada",
    page_icon=str(ASSETS_DIR / "mascote.png") if (ASSETS_DIR / "mascote.png").exists() else "🎓",
    layout="wide",
    initial_sidebar_state="collapsed",
)

TRILHAS = carregar_trilhas()

# =============================================================================
# DESIGN SYSTEM — tokens visuais
# =============================================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400;9..144,500;9..144,600;9..144,700&family=Inter:wght@400;500;600;700&family=IBM+Plex+Mono:wght@500;600&display=swap');

:root{
    --ink:        #0B1B33;
    --ink-2:      #16294A;
    --parchment:  #F6F1E4;
    --parchment-2:#EFE7D4;
    --brass:      #C6A15B;
    --brass-dark: #9C7A38;
    --crimson:    #A23B3B;
    --forest:     #2F6F52;
    --slate:      #4B5670;
    --line:       rgba(11,27,51,0.12);
}

html, body, [class*="css"]  { font-family: 'Inter', sans-serif; }
#MainMenu, footer, header {visibility: hidden;}
.stApp {
    background: radial-gradient(circle at 15% -10%, #16294A 0%, #0B1B33 55%) fixed;
}
.block-container { padding-top: 1.5rem; max-width: 1100px; }

h1, h2, h3, .display-font { font-family: 'Fraunces', serif; letter-spacing: -0.01em; }
.mono { font-family: 'IBM Plex Mono', monospace; letter-spacing: 0.02em; }

/* ---------- HERO / LANDING ---------- */
.hero-wrap{
    background: radial-gradient(circle at 15% 15%, var(--ink-2) 0%, var(--ink) 60%);
    border-radius: 22px;
    padding: 54px 52px 46px 52px;
    color: var(--parchment);
    position: relative;
    overflow: hidden;
    margin-bottom: 28px;
    border: 1px solid rgba(198,161,91,0.25);
}
.hero-wrap::before{
    content:"";
    position:absolute; inset:0;
    background-image: radial-gradient(rgba(198,161,91,0.14) 1px, transparent 1px);
    background-size: 22px 22px;
    opacity:0.5;
}
/* marca d'água grande do mascote, recolorida em tom dourado para conversar com a paleta */
.hero-watermark{
    position: absolute;
    right: -6%;
    bottom: -14%;
    height: 92%;
    width: auto;
    opacity: 0.16;
    filter: grayscale(0.25) sepia(0.65) hue-rotate(-14deg) saturate(2.1) brightness(1.35);
    z-index: 0;
    pointer-events: none;
}
.hero-content{ position: relative; z-index: 1; }
.hero-logo-row{
    display:flex; align-items:center; gap:18px;
    margin-bottom: 26px;
}
.hero-logo{
    height: 96px;
    width: auto;
    display: block;
    filter: drop-shadow(0 6px 18px rgba(0,0,0,0.35));
}
.hero-logo-divider{
    width: 1px;
    height: 62px;
    background: linear-gradient(180deg, transparent, rgba(198,161,91,0.55), transparent);
}
.hero-logo-caption{
    font-family:'IBM Plex Mono', monospace;
    font-size: 11.5px;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: rgba(246,241,228,0.55);
    line-height: 1.6;
}
.hero-eyebrow{
    font-family:'IBM Plex Mono', monospace;
    text-transform: uppercase;
    letter-spacing: 0.18em;
    font-size: 12px;
    color: var(--brass);
}
.hero-title{
    font-family:'Fraunces', serif;
    font-size: 46px;
    font-weight: 600;
    line-height: 1.08;
    margin: 14px 0 12px 0;
    max-width: 640px;
    color: var(--parchment);
}
.hero-title em{ font-style: italic; color: var(--brass); }
.hero-sub{
    font-size: 16.5px;
    color: rgba(246,241,228,0.78);
    max-width: 520px;
    line-height: 1.55;
}
.hero-stats{
    display:flex; gap: 34px; margin-top: 30px;
    flex-wrap: wrap;
    padding-top: 24px;
    border-top: 1px solid rgba(198,161,91,0.22);
}
.hero-stat-num{ font-family:'IBM Plex Mono', monospace; font-size: 26px; color: var(--brass); font-weight:600; }
.hero-stat-label{ font-size: 11.5px; color: rgba(246,241,228,0.6); text-transform: uppercase; letter-spacing: 0.08em; }

/* ---------- CARDS GERAIS ---------- */
.paper-card{
    background: #FFFDF8;
    border: 1px solid var(--line);
    border-top: 3px solid var(--brass);
    border-radius: 16px;
    padding: 28px 28px 26px 28px;
    box-shadow: 0 1px 2px rgba(11,27,51,0.04);
}
.st-key-card_vazio, .st-key-card_pontos_fracos, .st-key-card_reforco{
    background: #FFFDF8;
    border: 1px solid var(--line);
    border-top: 3px solid var(--brass);
    border-radius: 16px;
    padding: 26px 26px 22px 26px;
    box-shadow: 0 1px 2px rgba(11,27,51,0.04);
}
.st-key-card_vazio p, .st-key-card_pontos_fracos p, .st-key-card_reforco p,
.st-key-card_vazio span, .st-key-card_reforco span {
    color: var(--ink) !important;
}
.st-key-card_reforco .stButton>button[kind="primary"]{ margin-top: 6px; }

/* card do gráfico fica escuro (o st.bar_chart nativo já renderiza em tom
   escuro herdado do tema — em vez de lutar contra isso, harmonizamos) */
.st-key-card_grafico_area{
    background: linear-gradient(180deg, var(--ink-2) 0%, var(--ink) 100%);
    border: 1px solid rgba(198,161,91,0.28);
    border-radius: 16px;
    padding: 22px 24px 10px 24px;
}
.st-key-card_grafico_area .display-font{ color: var(--parchment) !important; }
.trilha-card{
    background:#FFFDF8;
    border:1px solid var(--line);
    border-top: 3px solid var(--brass);
    border-radius:16px;
    padding:22px 22px 18px 22px;
    height:100%;
    position:relative;
    transition: box-shadow .15s ease, transform .15s ease;
}
.trilha-card:hover{ box-shadow: 0 8px 22px rgba(11,27,51,0.10); transform: translateY(-2px); }
.trilha-eyebrow{
    font-family:'IBM Plex Mono', monospace; font-size:11px; letter-spacing:0.1em;
    text-transform:uppercase; color: var(--brass-dark);
}
.trilha-titulo{ font-family:'Fraunces', serif; font-size:21px; font-weight:600; color:var(--ink); margin: 6px 0 4px 0;}
.trilha-desc{ font-size: 13px; color: var(--slate); line-height:1.4; min-height: 34px;}
.badge-count{
    display:inline-block; margin-top:10px; font-family:'IBM Plex Mono', monospace;
    font-size: 12px; color: var(--forest); background: rgba(47,111,82,0.10);
    padding: 3px 10px; border-radius: 20px;
}
.badge-empty{
    display:inline-block; margin-top:10px; font-family:'IBM Plex Mono', monospace;
    font-size: 12px; color: var(--slate); background: rgba(75,86,112,0.08);
    padding: 3px 10px; border-radius: 20px;
}

/* ---------- STAMP / SELO ---------- */
.stamp{
    display:inline-flex; align-items:center; justify-content:center;
    width: 46px; height:46px; border-radius:50%;
    border: 2px solid var(--brass);
    color: var(--brass);
    font-family:'Fraunces', serif; font-weight:700; font-size:18px;
    transform: rotate(-8deg);
}

/* ---------- STATUS BAR (jogo) ---------- */
.stat-pill{
    background:#FFFDF8; border:1px solid var(--line); border-radius:12px;
    padding: 10px 14px; text-align:center;
}
.stat-pill .val{ font-family:'IBM Plex Mono', monospace; font-weight:600; font-size:18px; color: var(--ink);}
.stat-pill .lbl{ font-size:10.5px; text-transform:uppercase; letter-spacing:0.08em; color:var(--slate);}

/* ---------- QUESTION CARD ---------- */
.exam-letterhead{
    display:flex; justify-content:space-between; align-items:baseline;
    border-bottom: 2px solid var(--ink); padding-bottom:10px; margin-bottom:16px;
}
.exam-letterhead .prova{ font-family:'IBM Plex Mono', monospace; font-size:11.5px; color:var(--slate); text-transform:uppercase; letter-spacing:0.08em;}
.exam-letterhead .fase{ font-family:'Fraunces', serif; font-weight:600; color:var(--ink); font-size:15px;}
.question-card{
    background:#FFFDF8;
    border:1px solid var(--line);
    border-left: 4px solid var(--brass);
    border-radius: 14px;
    padding: 26px 28px;
    margin-bottom: 18px;
    font-size: 15.5px;
    line-height: 1.65;
    color: #1E2740;
}

/* ---------- BUTTONS ---------- */
.stButton>button{
    width: 100%;
    border-radius: 10px;
    font-weight: 600;
    font-family:'Inter', sans-serif;
    border: 1px solid var(--brass);
    background: linear-gradient(180deg, #DCBD82, var(--brass));
    color: var(--ink);
    padding: 0.55rem 0;
    transition: all .15s ease;
}
.stButton>button:hover{ filter: brightness(1.06); }
.stButton>button[kind="secondary"]{
    background: rgba(255,255,255,0.05);
    color: var(--parchment);
    border: 1px solid rgba(198,161,91,0.3);
}
.stButton>button[kind="secondary"]:hover{
    background: rgba(255,255,255,0.1); border-color: var(--brass);
}

/* auth tabs */
.stTabs [data-baseweb="tab-list"] { gap: 4px; }
.stTabs [data-baseweb="tab"] { font-family:'Inter'; font-weight:600; }

hr{ border-color: var(--line); }

/* ---------- AUTH CARD (login/cadastro centralizado) ---------- */
.st-key-auth_card{
    background: linear-gradient(180deg, var(--ink-2) 0%, var(--ink) 100%);
    border: 1px solid rgba(198,161,91,0.28);
    border-radius: 28px;
    padding: 40px 34px 26px 34px;
    text-align: center;
    box-shadow: 0 24px 60px rgba(0,0,0,0.30);
    position: relative;
}
/* CORINGA: por padrão, todo texto dentro do card fica claro — o tema do
   Streamlit (config.toml) força cor escura em muitos elementos internos com
   prioridade alta, então garantimos aqui a cor certa antes das exceções abaixo. */
.st-key-auth_card,
.st-key-auth_card p,
.st-key-auth_card span,
.st-key-auth_card div,
.st-key-auth_card label,
.st-key-auth_card .stMarkdown {
    color: var(--parchment) !important;
}
.auth-logo-badge{
    width: 84px; height: 84px; border-radius: 50%;
    margin: 0 auto 16px auto;
    background: radial-gradient(circle at 35% 30%, rgba(198,161,91,0.22), rgba(198,161,91,0.02) 72%);
    border: 1px solid rgba(198,161,91,0.38);
    display: flex; align-items: center; justify-content: center;
    padding: 12px;
    font-size: 32px;
}
.auth-logo-badge img{ width: 100%; height: 100%; object-fit: contain; filter: drop-shadow(0 4px 10px rgba(0,0,0,0.45)); }
.auth-wordmark{
    font-family:'Fraunces', serif; font-weight: 600; font-size: 23px;
    letter-spacing: -0.01em;
}
.auth-wordmark span{ color: var(--brass) !important; }
.auth-tagline{
    font-family:'IBM Plex Mono', monospace; font-size: 10.5px; letter-spacing: 0.12em;
    text-transform: uppercase; color: rgba(246,241,228,0.5) !important;
    margin-top: 5px; margin-bottom: 28px;
}
.auth-greeting{
    font-family:'Fraunces', serif; font-size: 18px; font-weight: 600;
    margin: 2px 0 16px 0; text-align: left;
}
.auth-footer{
    margin-top: 20px; font-size: 10.5px; color: rgba(246,241,228,0.38) !important; text-align: center;
    line-height: 1.5;
}

/* inputs, labels, checkbox e botão DENTRO do auth-card (fundo escuro) */
.st-key-auth_card div[data-testid="stWidgetLabel"] p{
    color: rgba(246,241,228,0.7) !important;
    text-align: left; font-size: 12.5px; font-weight: 500;
}
.st-key-auth_card .stTextInput input{
    background: rgba(255,255,255,0.05) !important;
    border: 1px solid rgba(198,161,91,0.28) !important;
    border-radius: 10px !important;
    color: var(--parchment) !important;
}
.st-key-auth_card .stTextInput input::placeholder{ color: rgba(246,241,228,0.32) !important; }
.st-key-auth_card .stCheckbox label p,
.st-key-auth_card .stCheckbox label span{
    color: rgba(246,241,228,0.85) !important; font-size: 13px; text-align: left;
}
.st-key-auth_card .stButton>button[kind="primary"]{
    background: linear-gradient(180deg, #DCBD82, var(--brass)) !important;
    border: 1px solid var(--brass) !important;
    font-weight: 700;
    border-radius: 12px !important;
    padding: 0.7rem 0 !important;
    margin-top: 4px;
}
.st-key-auth_card .stButton>button[kind="primary"],
.st-key-auth_card .stButton>button[kind="primary"] p,
.st-key-auth_card .stButton>button[kind="primary"] span{ color: var(--ink) !important; }
.st-key-auth_card .stButton>button[kind="primary"]:hover{ filter: brightness(1.06); }

/* botão secundário DENTRO do card escuro (usado no toggle Entrar/Criar conta) */
.st-key-auth_card .stButton>button[kind="secondary"]{
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(198,161,91,0.22) !important;
}
.st-key-auth_card .stButton>button[kind="secondary"],
.st-key-auth_card .stButton>button[kind="secondary"] p,
.st-key-auth_card .stButton>button[kind="secondary"] span{ color: rgba(246,241,228,0.65) !important; }
.st-key-auth_card .stButton>button[kind="secondary"]:hover{
    background: rgba(255,255,255,0.09) !important;
    border-color: rgba(198,161,91,0.4) !important;
}
.st-key-auth_card .stButton>button[kind="secondary"]:hover,
.st-key-auth_card .stButton>button[kind="secondary"]:hover p,
.st-key-auth_card .stButton>button[kind="secondary"]:hover span{ color: var(--parchment) !important; }

/* toggle Entrar / Criar conta — dois botões lado a lado, mais compactos que o CTA principal */
.st-key-auth_toggle{
    background: rgba(255,255,255,0.03);
    border-radius: 14px;
    padding: 5px;
    margin-bottom: 22px;
}
.st-key-auth_toggle .stButton>button{
    padding: 0.42rem 0 !important;
    font-size: 13.5px !important;
    margin-top: 0 !important;
}
.st-key-auth_toggle [data-testid="column"]{ padding: 0 3px; }

/* ---------- NAV (Trilhas / Desempenho) ---------- */
.st-key-nav_bar{
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(198,161,91,0.18);
    border-radius: 14px;
    padding: 5px;
    margin-bottom: 22px;
    max-width: 360px;
}
.st-key-nav_bar .stButton>button{
    padding: 0.4rem 0 !important; font-size: 13.5px !important;
}

/* ---------- WORLD CARD (seleção de trilha, estilo Duolingo) ---------- */
.world-card{
    background: linear-gradient(180deg, #FFFDF8 0%, #FBF6EA 100%);
    border: 1px solid var(--line);
    border-radius: 18px;
    padding: 20px 20px 16px 20px;
    height: 100%;
    position: relative;
    transition: box-shadow .15s ease, transform .15s ease;
}
.world-card:hover{ box-shadow: 0 10px 26px rgba(0,0,0,0.18); transform: translateY(-3px); }
.world-card.concluida{ border-color: rgba(47,111,82,0.4); }
.world-badge{
    width: 56px; height: 56px; border-radius: 50%;
    display:flex; align-items:center; justify-content:center;
    font-size: 26px;
    margin-bottom: 12px;
    box-shadow: inset 0 0 0 3px rgba(255,255,255,0.5);
}
.world-titulo{ font-family:'Fraunces', serif; font-weight:600; font-size:18px; color:var(--ink); line-height:1.2; }
.world-eyebrow{
    font-family:'IBM Plex Mono', monospace; font-size:10.5px; letter-spacing:0.08em;
    text-transform:uppercase; color: var(--slate); margin-bottom: 3px;
}
.world-desc{ font-size:12.5px; color:var(--slate); line-height:1.4; margin: 6px 0 12px 0; min-height: 32px;}
.world-status{
    font-family:'IBM Plex Mono', monospace; font-size:11px; color:var(--slate);
    display:flex; justify-content:space-between; margin-bottom:4px;
}
.world-status .pct{ font-weight:600; color: var(--brass-dark); }
.world-card.concluida .world-status .pct{ color: var(--forest); }
.world-progress-track{
    background: rgba(11,27,51,0.08); border-radius: 20px; height: 8px; overflow:hidden; margin-bottom:14px;
}
.world-progress-fill{ background: linear-gradient(90deg, var(--brass), var(--brass-dark)); height:100%; border-radius:20px; }
.world-card.concluida .world-progress-fill{ background: linear-gradient(90deg, var(--forest), #1f5138); }
.world-locked{ opacity: 0.5; }
.world-badge-empty{
    width:56px;height:56px;border-radius:50%;
    display:flex;align-items:center;justify-content:center;font-size:22px;
    background: rgba(11,27,51,0.06); margin-bottom:12px; color: var(--slate);
}

.missed-item{
    display:flex; justify-content:space-between; align-items:center;
    background:#FFFDF8; border:1px solid var(--line); border-left:3px solid var(--crimson);
    border-radius:10px; padding:10px 14px; margin-bottom:8px;
}
.missed-item .info{ font-size:13px; color:var(--ink); }
.missed-item .info .area{ color:var(--slate); font-size:11.5px; }
.missed-item .erros{
    font-family:'IBM Plex Mono', monospace; font-size:12px; color: var(--crimson);
    background: rgba(162,59,59,0.08); padding:2px 10px; border-radius:20px; white-space:nowrap;
}

/* ---------- CARDS "COMO FUNCIONA" ---------- */
.step-card{
    background: #FFFDF8;
    border: 1px solid var(--line);
    border-top: 3px solid var(--brass);
    border-radius: 14px;
    padding: 18px 16px;
    height: 100%;
}
.step-num{ color: var(--brass-dark); font-weight: 600; font-size: 12.5px; }
.step-title{ font-family:'Fraunces', serif; font-weight: 600; color: var(--ink); font-size: 14.5px; margin: 6px 0 4px 0; }
.step-desc{ font-size: 12px; color: var(--slate); line-height: 1.4; }

/* ---------- FIX DE CONTRASTE: WIDGETS NATIVOS DO STREAMLIT ---------- */
/* Com o fundo escuro permanente, o padrão passa a ser texto claro em todo
   widget nativo do Streamlit. Os cards "de papel" (trilha-card, paper-card,
   question-card, step-card, stat-pill) já definem sua própria cor escura
   explicitamente nas classes acima, então não são afetados por esta regra —
   eles não contêm nenhum widget interativo do Streamlit por dentro. */
.stMarkdown p, .stMarkdown li, .stMarkdown span, .stMarkdown strong,
.stTabs p, .stTabs span,
.stExpander p, .stExpander span, .stExpander summary,
.stAlert p, .stAlert div {
    color: var(--parchment);
}
div[data-testid="stWidgetLabel"] p,
div[data-testid="stWidgetLabel"] label {
    color: var(--parchment) !important;
    font-weight: 600;
}
.stRadio [role="radiogroup"] label {
    color: var(--parchment) !important;
}
.stRadio [role="radiogroup"] label p,
.stRadio [role="radiogroup"] label span {
    color: var(--parchment) !important;
    opacity: 1 !important;
}
.stRadio [role="radiogroup"] label:hover p {
    color: var(--brass) !important;
}
/* bolinha do radio selecionada usa o dourado da marca, não o vermelho padrão */
.stRadio [role="radiogroup"] label div:first-child > div {
    border-color: var(--brass) !important;
}
.stRadio [role="radiogroup"] label div:first-child > div > div {
    background-color: var(--brass) !important;
}
.stTextInput input, .stTextInput label p {
    color: var(--parchment) !important;
    background-color: rgba(255,255,255,0.05) !important;
    border-color: rgba(198,161,91,0.28) !important;
}
.stTextInput input::placeholder { color: rgba(246,241,228,0.35); }
.stCheckbox label p, .stCheckbox label span { color: var(--parchment) !important; }
.stExpander{ border-color: rgba(198,161,91,0.22) !important; }

/* exceção: todo texto dentro dos cards "de papel" continua escuro, mesmo
   estando tecnicamente dentro de um .stMarkdown — usamos cor explícita (não
   "inherit") porque o <p> gerado pelo markdown já teria sido forçado claro
   pela regra global acima antes de chegar no <strong>. */
.question-card, .question-card p, .question-card strong, .question-card b, .question-card span {
    color: #1E2740 !important;
}
.trilha-desc, .trilha-desc p, .trilha-desc strong,
.world-desc, .world-desc p, .world-desc strong,
.step-desc, .step-desc p, .step-desc strong {
    color: var(--slate) !important;
}
.paper-card p, .paper-card strong, .paper-card span, .paper-card li {
    color: var(--ink) !important;
}
</style>
""", unsafe_allow_html=True)

# =============================================================================
# ESTADOS DE SESSÃO
# =============================================================================
db.inicializar_banco()

if "usuario_logado" not in st.session_state:
    st.session_state.usuario_logado = None
if "trilha_selecionada" not in st.session_state:
    st.session_state.trilha_selecionada = None
if "pagina" not in st.session_state:
    st.session_state.pagina = "trilhas"
if "fase_atual" not in st.session_state:
    st.session_state.fase_atual = 0
if "xp" not in st.session_state:
    st.session_state.xp = 0
if "vidas" not in st.session_state:
    st.session_state.vidas = 3
if "streak" not in st.session_state:
    st.session_state.streak = 0
if "respostas_dadas" not in st.session_state:
    st.session_state.respostas_dadas = {}
if "modo_resposta" not in st.session_state:
    st.session_state.modo_resposta = True
if "trilha_reforco" not in st.session_state:
    st.session_state.trilha_reforco = None


def reiniciar_trilha():
    st.session_state.fase_atual = 0
    st.session_state.xp = 0
    st.session_state.vidas = 3
    st.session_state.streak = 0
    st.session_state.respostas_dadas = {}
    st.session_state.modo_resposta = True


# =============================================================================
# TELA DE AUTENTICAÇÃO (landing profissional)
# =============================================================================
def tela_autenticacao():
    total_provas = len(TRILHAS)
    total_questoes = sum(t.total_questoes for t in TRILHAS.values())

    st.write("")
    col_l, col_mid, col_r = st.columns([1, 1.15, 1])

    with col_mid:
        badge_img = (
            f'<img src="data:image/png;base64,{MASCOTE_B64}" alt="Gabaritando App" />'
            if MASCOTE_B64 else "🎓"
        )
        with st.container(key="auth_card"):
            st.markdown(f"""
                <div class="auth-logo-badge">{badge_img}</div>
                <div class="auth-wordmark">Gabaritando<span>App</span></div>
                <div class="auth-tagline">Estude sério. Jogue pra ganhar.</div>
            """, unsafe_allow_html=True)

            if "auth_modo" not in st.session_state:
                st.session_state.auth_modo = "entrar"

            with st.container(key="auth_toggle"):
                col_t1, col_t2 = st.columns(2, gap="small")
                with col_t1:
                    if st.button(
                        "Entrar",
                        key="btn_modo_entrar",
                        type="primary" if st.session_state.auth_modo == "entrar" else "secondary",
                        use_container_width=True,
                    ):
                        st.session_state.auth_modo = "entrar"
                        st.rerun()
                with col_t2:
                    if st.button(
                        "Criar conta",
                        key="btn_modo_registro",
                        type="primary" if st.session_state.auth_modo == "registro" else "secondary",
                        use_container_width=True,
                    ):
                        st.session_state.auth_modo = "registro"
                        st.rerun()

            if st.session_state.auth_modo == "entrar":
                st.markdown('<div class="auth-greeting">Bem-vindo de volta 👋</div>', unsafe_allow_html=True)
                email = st.text_input("E-mail", key="login_email", placeholder="seu@email.com")
                senha = st.text_input("Senha", type="password", key="login_senha", placeholder="••••••••")
                st.checkbox("Manter conectado neste navegador", value=True, key="manter_conectado")

                if st.button("→  Acessar plataforma", type="primary", key="btn_login", use_container_width=True):
                    user = db.buscar_usuario(email.strip().lower())
                    if user and user["senha"] == senha:
                        if user["status"] == "aprovado":
                            st.session_state.usuario_logado = user["email"]
                            st.success("Login efetuado com sucesso!")
                            st.rerun()
                        else:
                            st.warning("⚠️ Conta aguardando aprovação do administrador.")
                    else:
                        st.error("E-mail ou senha incorretos.")

            else:
                st.markdown('<div class="auth-greeting">Crie sua conta grátis</div>', unsafe_allow_html=True)
                nome = st.text_input("Nome completo", key="reg_nome", placeholder="Como podemos te chamar?")
                email_reg = st.text_input("E-mail", key="reg_email", placeholder="seu@email.com")
                senha_reg = st.text_input("Senha", type="password", key="reg_senha", placeholder="crie uma senha")

                if st.button("→  Solicitar cadastro", type="primary", key="btn_registro", use_container_width=True):
                    email_norm = email_reg.strip().lower()
                    if not (email_norm and senha_reg and nome):
                        st.warning("Preencha todos os campos do formulário.")
                    elif db.buscar_usuario(email_norm):
                        st.error("E-mail já cadastrado.")
                    else:
                        db.criar_usuario(email_norm, nome.strip(), senha_reg)
                        st.success("✅ Cadastro solicitado! Aguarde a aprovação do administrador.")

            st.markdown(
                '<div class="auth-footer">© 2026 Gabaritando App · feito pra quem estuda sério, sem perder o jogo.</div>',
                unsafe_allow_html=True,
            )

    st.write("")
    st.write("")

    # ---------- seção institucional / marketing, abaixo do login ----------
    watermark_tag = (
        f'<img src="data:image/png;base64,{MASCOTE_B64}" class="hero-watermark" alt="" />'
        if MASCOTE_B64 else ""
    )
    st.markdown(f"""
    <div class="hero-wrap">
        {watermark_tag}
        <div class="hero-content" style="text-align:center;">
            <div class="hero-eyebrow">Plataforma de Estudos · Concursos & Vestibulares</div>
            <div class="hero-title" style="max-width:100%; margin-left:auto; margin-right:auto;">
                Sua aprovação começa <em>com disciplina</em>, não com sorte.
            </div>
            <div class="hero-sub" style="max-width:560px; margin:0 auto;">
                Trilhas gamificadas com provas oficiais na íntegra — ENEM, OAB e concursos públicos —
                para você treinar como se fosse o dia da prova, com gabarito comentado e progresso real.
            </div>
            <div class="hero-stats" style="justify-content:center; border-top:none; padding-top:8px;">
                <div><div class="hero-stat-num">{total_provas:02d}</div><div class="hero-stat-label">Trilhas ativas</div></div>
                <div><div class="hero-stat-num">{total_questoes}</div><div class="hero-stat-label">Questões oficiais</div></div>
                <div><div class="hero-stat-num">100%</div><div class="hero-stat-label">Gabarito comentado</div></div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="display-font" style="text-align:center; font-size:22px; font-weight:600; color:var(--ink); margin:6px 0 18px 0;">Como funciona</div>', unsafe_allow_html=True)

    passos = [
        ("01", "Escolha a trilha", "ENEM, OAB, INSS, PF ou concurso de prefeitura."),
        ("02", "Responda fase a fase", "Cada questão é uma fase, com vidas e sequência de acertos."),
        ("03", "Acompanhe seu XP", "Ganhe pontos por acerto e bônus por sequência (streak)."),
        ("04", "Revise o gabarito", "Veja a resposta correta comentada antes de avançar."),
    ]
    cols_passos = st.columns(4)
    for col, (num, titulo, desc) in zip(cols_passos, passos):
        col.markdown(f"""
        <div class="step-card">
            <div class="step-num mono">{num}</div>
            <div class="step-title">{titulo}</div>
            <div class="step-desc">{desc}</div>
        </div>
        """, unsafe_allow_html=True)



# =============================================================================
# PAINEL ADMINISTRATIVO
# =============================================================================
def painel_admin():
    pendentes = db.listar_pendentes()

    if not pendentes:
        st.info("Nenhuma solicitação de acesso pendente.")
    else:
        for dados in pendentes:
            col1, col2, col3 = st.columns([2.4, 1, 1])
            col1.markdown(f"👤 **{dados['nome']}**  \n`{dados['email']}`")
            if col2.button("✅ Aprovar", key=f"app_{dados['email']}", use_container_width=True):
                db.atualizar_status_usuario(dados["email"], "aprovado")
                st.success(f"Acesso liberado para {dados['nome']}!")
                st.rerun()
            if col3.button("✕ Recusar", key=f"rec_{dados['email']}", type="secondary", use_container_width=True):
                db.remover_usuario(dados["email"])
                st.warning(f"Solicitação negada para {dados['nome']}.")
                st.rerun()

    with st.expander("👥 Ver todos os usuários cadastrados"):
        todos = db.listar_todos()
        for u in todos:
            status_icon = {"aprovado": "🟢", "pendente": "🟡"}.get(u["status"], "⚪")
            st.markdown(f"{status_icon} **{u['nome']}** · `{u['email']}` · {u['perfil']} · {u['status']}")


# =============================================================================
# SELEÇÃO DE TRILHAS
# =============================================================================
CATEGORIA_ESTILO = {
    "ENEM":               {"icone": "🎓", "cor": "#2F6F52"},
    "OAB":                {"icone": "⚖️", "cor": "#16294A"},
    "INSS":                {"icone": "🏥", "cor": "#1E6E7A"},
    "Polícia Federal":    {"icone": "🛡️", "cor": "#A23B3B"},
    "Prefeitura":         {"icone": "🏛️", "cor": "#6B4B9E"},
}


def _estilo_categoria(cat):
    return CATEGORIA_ESTILO.get(cat, {"icone": "📚", "cor": "#9C7A38"})


def barra_navegacao():
    with st.container(key="nav_bar"):
        col_n1, col_n2 = st.columns(2, gap="small")
        with col_n1:
            if st.button("🗺️ Trilhas", key="nav_trilhas",
                         type="primary" if st.session_state.pagina == "trilhas" else "secondary",
                         use_container_width=True):
                st.session_state.pagina = "trilhas"
                st.rerun()
        with col_n2:
            if st.button("📊 Meu desempenho", key="nav_desempenho",
                         type="primary" if st.session_state.pagina == "desempenho" else "secondary",
                         use_container_width=True):
                st.session_state.pagina = "desempenho"
                st.rerun()


def tela_selecao_trilhas():
    email = st.session_state.usuario_logado

    st.markdown('<div class="display-font" style="font-size:28px; font-weight:600; color:var(--parchment);">🗺️ Selecione sua trilha de estudos</div>', unsafe_allow_html=True)
    st.markdown('<div style="color:rgba(246,241,228,0.65); margin-bottom:20px;">Cada trilha reúne uma prova oficial completa, transformada em fases gamificadas.</div>', unsafe_allow_html=True)

    categorias = categorias_disponiveis(TRILHAS)
    cols = st.columns(3)

    idx = 0
    for cat in categorias:
        trilhas_cat = [t for t in TRILHAS.values() if t.categoria == cat]
        estilo = _estilo_categoria(cat)
        with cols[idx % 3]:
            if trilhas_cat:
                for t in trilhas_cat:
                    respondidas, acertos = db.progresso_trilha(email, t.chave)
                    pct = int((respondidas / t.total_questoes) * 100) if t.total_questoes else 0
                    concluida = respondidas >= t.total_questoes and t.total_questoes > 0
                    taxa_acerto = int((acertos / respondidas) * 100) if respondidas else None

                    if concluida:
                        status_label = f"Concluída · {taxa_acerto}% de acerto"
                        cta = "🔄 Refazer trilha"
                    elif respondidas > 0:
                        status_label = f"Em andamento"
                        cta = "▶️ Continuar"
                    else:
                        status_label = "Não iniciada"
                        cta = "🚀 Começar"

                    st.markdown(f"""
                    <div class="world-card {'concluida' if concluida else ''}">
                        <div class="world-badge" style="background:{estilo['cor']}22;">{estilo['icone']}</div>
                        <div class="world-eyebrow">{t.categoria} · {t.ano}</div>
                        <div class="world-titulo">{t.titulo}</div>
                        <div class="world-desc">{t.descricao}</div>
                        <div class="world-status"><span style="color:var(--slate);">{status_label}</span><span class="pct">{pct}%</span></div>
                        <div class="world-progress-track"><div class="world-progress-fill" style="width:{pct}%;"></div></div>
                    </div>
                    """, unsafe_allow_html=True)
                    if st.button(cta, key=f"btn_{t.chave}", use_container_width=True):
                        st.session_state.trilha_selecionada = t.chave
                        reiniciar_trilha()
                        st.rerun()
                    st.write("")
            else:
                st.markdown(f"""
                <div class="world-card world-locked">
                    <div class="world-badge-empty">🔒</div>
                    <div class="world-eyebrow">{cat}</div>
                    <div class="world-titulo">Em breve</div>
                    <div class="world-desc">Envie o conteúdo da prova para liberar esta trilha.</div>
                </div>
                """, unsafe_allow_html=True)
                st.button("Em breve", key=f"btn_disabled_{cat}", disabled=True, use_container_width=True)
                st.write("")
        idx += 1


# =============================================================================
# DESEMPENHO (gráficos, pontos fracos, prova de reforço)
# =============================================================================
def montar_trilha_reforco(email):
    from loader import Trilha
    erradas = db.questoes_mais_erradas(email, limite=25)
    questoes = []
    for item in erradas:
        trilha_original = TRILHAS.get(item["trilha"])
        if not trilha_original:
            continue
        q = next((x for x in trilha_original.questoes if x["id"] == item["questao_id"]), None)
        if q:
            questoes.append(q)
    if not questoes:
        return None
    return Trilha(
        chave="reforco",
        titulo="Prova de Reforço",
        categoria="Reforço",
        descricao="Questões que você mais errou, reunidas pra treinar de novo.",
        ano="",
        questoes=questoes,
    )


def tela_desempenho():
    email = st.session_state.usuario_logado
    resumo = db.resumo_geral(email)
    total = resumo["total"] or 0
    acertos = resumo["acertos"] or 0

    st.markdown('<div class="display-font" style="font-size:28px; font-weight:600; color:var(--parchment);">📊 Meu desempenho</div>', unsafe_allow_html=True)

    if total == 0:
        with st.container(key="card_vazio"):
            st.write("Você ainda não respondeu nenhuma questão. Comece uma trilha pra gente começar a montar seu raio-x de desempenho! 🚀")
        return

    taxa_geral = (acertos / total) * 100

    col1, col2, col3 = st.columns(3)
    for col, val, lbl in [
        (col1, total, "Questões respondidas"),
        (col2, acertos, "Acertos"),
        (col3, f"{taxa_geral:.0f}%", "Taxa de acerto geral"),
    ]:
        col.markdown(f'<div class="stat-pill"><div class="val">{val}</div><div class="lbl">{lbl}</div></div>', unsafe_allow_html=True)

    st.write("")

    # ---- desempenho por área ----
    por_area = db.desempenho_por_area(email)
    if por_area:
        with st.container(key="card_grafico_area"):
            st.markdown('<div class="display-font" style="font-size:18px;font-weight:600;color:var(--ink);margin-bottom:10px;">Acertos por área</div>', unsafe_allow_html=True)
            dados_grafico = {item["area"]: round((item["acertos"] or 0) / item["total"] * 100, 1) for item in por_area}
            st.bar_chart(dados_grafico, color="#C6A15B", height=280)
        st.write("")

    # ---- pontos fracos + prova de reforço ----
    erradas = db.questoes_mais_erradas(email, limite=8)
    col_fracos, col_reforco = st.columns([1.4, 1])

    with col_fracos:
        with st.container(key="card_pontos_fracos"):
            st.markdown('<div class="display-font" style="font-size:18px;font-weight:600;color:var(--ink);margin-bottom:12px;">Questões que mais te derrubaram</div>', unsafe_allow_html=True)
            if not erradas:
                st.write("Nenhum erro registrado até agora — mandando bem! 🎯")
            else:
                for e in erradas:
                    trilha_obj = TRILHAS.get(e["trilha"])
                    titulo_trilha = trilha_obj.titulo if trilha_obj else e["trilha"]
                    st.markdown(f"""
                    <div class="missed-item">
                        <div class="info"><b>Questão {e['questao_id']}</b> · {titulo_trilha}<br><span class="area">{e.get('area') or ''}</span></div>
                        <div class="erros">{e['erros']}x errada</div>
                    </div>
                    """, unsafe_allow_html=True)

    with col_reforco:
        with st.container(key="card_reforco"):
            st.markdown('<div class="display-font" style="font-size:18px;font-weight:600;color:var(--ink);text-align:center;">Prova de reforço</div>', unsafe_allow_html=True)
            st.markdown('<div style="font-size:12.5px;color:var(--slate);margin:8px 0 16px 0;text-align:center;">Uma trilha extra, montada só com as questões que você mais errou.</div>', unsafe_allow_html=True)
            if erradas:
                if st.button("🎯 Gerar prova de reforço", key="btn_reforco", use_container_width=True, type="primary"):
                    trilha_reforco = montar_trilha_reforco(email)
                    if trilha_reforco:
                        st.session_state.trilha_reforco = trilha_reforco
                        st.session_state.trilha_selecionada = "reforco"
                        reiniciar_trilha()
                        st.rerun()
            else:
                st.caption("Ainda não há erros suficientes pra montar uma prova de reforço.")
        st.markdown('</div>', unsafe_allow_html=True)


# =============================================================================
# FLUXO GAMIFICADO DA TRILHA
# =============================================================================
def tela_trilha():
    if st.button("⬅️ Trocar de trilha", key="btn_trocar"):
        st.session_state.trilha_selecionada = None
        st.session_state.trilha_reforco = None
        st.session_state.pagina = "trilhas"
        st.rerun()

    if st.session_state.trilha_selecionada == "reforco" and st.session_state.trilha_reforco:
        trilha = st.session_state.trilha_reforco
    else:
        trilha = TRILHAS[st.session_state.trilha_selecionada]
    questoes = trilha.questoes
    total_fases = len(questoes)

    col_xp, col_vidas, col_streak, col_fase = st.columns(4)
    fase_num = min(st.session_state.fase_atual + 1, total_fases)

    for col, val, lbl in [
        (col_xp, st.session_state.xp, "XP"),
        (col_vidas, "❤️" * st.session_state.vidas if st.session_state.vidas > 0 else "💔", "Vidas"),
        (col_streak, f"{st.session_state.streak}x", "Streak"),
        (col_fase, f"{fase_num}/{total_fases}", "Fase"),
    ]:
        col.markdown(f'<div class="stat-pill"><div class="val">{val}</div><div class="lbl">{lbl}</div></div>', unsafe_allow_html=True)

    st.progress(min(st.session_state.fase_atual / total_fases, 1.0))
    st.write("")

    if st.session_state.vidas <= 0:
        st.markdown('<div class="paper-card" style="text-align:center;">', unsafe_allow_html=True)
        st.markdown('<div class="stamp" style="border-color:var(--crimson); color:var(--crimson); margin:0 auto 10px auto;">✕</div>', unsafe_allow_html=True)
        st.error("**Game Over!** Suas vidas acabaram.")
        st.write(f"Você conquistou **{st.session_state.xp} XP** nesta rodada.")
        if st.button("🔄 Tentar novamente"):
            reiniciar_trilha()
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    elif st.session_state.fase_atual >= total_fases:
        st.balloons()
        st.markdown('<div class="paper-card" style="text-align:center;">', unsafe_allow_html=True)
        st.markdown('<div class="stamp" style="margin:0 auto 10px auto;">✓</div>', unsafe_allow_html=True)
        st.success(f"🎉 **Parabéns! Você completou a trilha do {trilha.titulo}!**")

        total_acertos = sum(1 for r in st.session_state.respostas_dadas.values() if r["correta"])
        taxa = (total_acertos / total_fases) * 100

        st.write(f"📊 **Pontuação final:** {st.session_state.xp} XP")
        st.write(f"🎯 **Desempenho:** {total_acertos} de {total_fases} ({taxa:.1f}%)")

        if st.button("🚀 Reiniciar trilha"):
            reiniciar_trilha()
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    else:
        q = questoes[st.session_state.fase_atual]
        st.markdown(f"""
        <div class="exam-letterhead">
            <div class="prova">{trilha.titulo}</div>
            <div class="fase">Fase {st.session_state.fase_atual + 1} · Questão {q['id']} · {q.get('area','')}</div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f"<div class='question-card'>{q['enunciado']}</div>", unsafe_allow_html=True)

        opcoes_chaves = list(q["opcoes"].keys())
        escolha = st.radio(
            "Selecione a alternativa correta:",
            opcoes_chaves,
            format_func=lambda x: f"({x}) {q['opcoes'][x]}",
            key=f"q_{q['id']}",
        )

        col_btn1, col_btn2 = st.columns(2)

        if st.session_state.modo_resposta:
            if col_btn1.button("✅ Confirmar e avançar", type="primary"):
                e_correta = (escolha == q["gabarito"])
                st.session_state.respostas_dadas[q["id"]] = {
                    "resposta": escolha,
                    "correta": e_correta,
                }
                db.registrar_tentativa(
                    st.session_state.usuario_logado,
                    trilha.chave,
                    trilha.titulo,
                    q["id"],
                    q.get("area"),
                    q.get("subarea"),
                    e_correta,
                )
                if e_correta:
                    st.session_state.streak += 1
                    bonus_streak = st.session_state.streak * 10
                    st.session_state.xp += 100 + bonus_streak
                    st.toast(f"🎯 Resposta correta! +{100 + bonus_streak} XP", icon="🎉")
                else:
                    st.session_state.vidas -= 1
                    st.session_state.streak = 0
                    st.toast(f"❌ Errado! Gabarito correto: ({q['gabarito']})", icon="💔")

                st.session_state.modo_resposta = False
                st.rerun()
        else:
            status_anterior = st.session_state.respostas_dadas[q["id"]]["correta"]
            if status_anterior:
                st.success("✨ Resposta correta!")
            else:
                st.error(f"❌ Resposta incorreta. A alternativa certa era a **({q['gabarito']})**.")

            if col_btn2.button("➡️ Próxima fase", type="primary"):
                st.session_state.fase_atual += 1
                st.session_state.modo_resposta = True
                st.rerun()


# =============================================================================
# PAINEL PRINCIPAL
# =============================================================================
if st.session_state.usuario_logado is None:
    tela_autenticacao()
else:
    user_info = db.buscar_usuario(st.session_state.usuario_logado)
    if not user_info:
        # conta pode ter sido removida pelo admin nesse meio-tempo
        st.session_state.usuario_logado = None
        st.rerun()

    if MASCOTE_B64:
        st.markdown(f"""
        <div style="display:flex; align-items:center; gap:10px; margin-bottom:4px;">
            <img src="data:image/png;base64,{MASCOTE_B64}" style="height:34px;" alt="Gabaritando App" />
            <span class="mono" style="color:rgba(246,241,228,0.55); font-size:12px; text-transform:uppercase; letter-spacing:0.08em;">Gabaritando App</span>
        </div>
        """, unsafe_allow_html=True)

    col_usr1, col_usr2 = st.columns([3, 1])
    col_usr1.markdown(f"### 👋 Olá, **{user_info['nome']}**")
    if col_usr2.button("🚪 Sair"):
        st.session_state.usuario_logado = None
        st.session_state.trilha_selecionada = None
        st.rerun()

    if user_info["perfil"] == "admin":
        with st.expander("🛠️ Gestão de usuários (ADM)"):
            painel_admin()

    st.divider()

    if st.session_state.trilha_selecionada is None:
        barra_navegacao()
        if st.session_state.pagina == "desempenho":
            tela_desempenho()
        else:
            tela_selecao_trilhas()
    else:
        tela_trilha()
