# chatbot_app.py
import streamlit as st
import firebase_admin
import time
import google.generativeai as genai
from firebase_admin import credentials, db
import asyncio
from datetime import datetime
import json

# ---------------- CONFIG FIREBASE & GEMINI ----------------
ma_cle_firebase = "ServiceAccountKey.json"
GEMINI_API_KEY = "AIzaSyAgavTOe3r9V7tIU94M817X8OlquO6YhWI"  # 🔥 REMPLACEZ PAR VOTRE VRAIE CLÉ API GEMINI
url_bdd = "https://friendlychat-84296-default-rtdb.firebaseio.com"

# Fix Firebase initialization error
try:
    if not firebase_admin._apps:
        cred = credentials.Certificate(ma_cle_firebase)
        firebase_admin.initialize_app(cred, {'databaseURL': url_bdd})
    ref = db.reference("Discussion")
except Exception as e:
    st.error(f"❌ Erreur Firebase: {e}")
    st.stop()

# Fix Gemini configuration with error handling
try:
    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel("models/gemini-1.5-flash")
except Exception as e:
    st.error(f"❌ Erreur Gemini: Veuillez vérifier votre clé API")
    st.stop()

# ---------------- CONFIG STREAMLIT OPTIMISÉE ----------------
st.set_page_config(
    page_title="BotLink Pro",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ---------------- CSS ULTRA-MODERNE ----------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

/* Variables CSS */
:root {
    --primary: #6366f1;
    --primary-dark: #4f46e5;
    --secondary: #8b5cf6;
    --success: #10b981;
    --warning: #f59e0b;
    --danger: #ef4444;
    --dark: #1e293b;
    --light: #f8fafc;
    --gray: #64748b;
    --gray-light: #f1f5f9;
    --white: #ffffff;
    --shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
    --shadow-lg: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
    --border-radius: 16px;
    --transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

/* Reset et base */
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    min-height: 100vh;
}

/* Masquer les éléments Streamlit par défaut */
.stApp > header,
.stApp > div[data-testid="stToolbar"],
.stApp > div[data-testid="stDecoration"],
.stApp > footer,
#MainMenu,
.stApp > div[data-testid="stStatusWidget"] {
    display: none !important;
}

/* Container principal */
.main-container {
    max-width: 1200px;
    margin: 0 auto;
    padding: 20px;
    min-height: 100vh;
    display: flex;
    flex-direction: column;
}

/* Page de login moderne */
.login-container {
    display: flex;
    align-items: center;
    justify-content: center;
    min-height: 100vh;
    padding: 10px;
}

.login-card {
    background: rgba(255, 255, 255, 0.95);
    backdrop-filter: blur(20px);
    border-radius: 20px;
    padding: 25px 30px;
    box-shadow: var(--shadow-lg);
    border: 1px solid rgba(255, 255, 255, 0.2);
    max-width: 380px;
    width: 100%;
    animation: slideUp 0.6s ease-out;
}

@keyframes slideUp {
    from {
        opacity: 0;
        transform: translateY(20px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

.login-title {
    font-size: 2rem;
    font-weight: 700;
    color: var(--dark);
    text-align: center;
    margin-bottom: 8px;
    background: linear-gradient(135deg, var(--primary), var(--secondary));
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.login-subtitle {
    font-size: 0.95rem;
    color: var(--gray);
    text-align: center;
    margin-bottom: 20px;
}

/* Chat container */
.chat-container {
    background: var(--white);
    border-radius: 24px;
    box-shadow: var(--shadow-lg);
    overflow: hidden;
    flex-grow: 1;
    display: flex;
    flex-direction: column;
    max-height: 80vh;
    backdrop-filter: blur(20px);
}

.chat-header {
    background: linear-gradient(135deg, var(--primary), var(--secondary));
    color: var(--white);
    padding: 20px 25px;
    display: flex;
    align-items: center;
    justify-content: space-between;
}

.chat-header h1 {
    font-size: 1.5rem;
    font-weight: 600;
    margin: 0;
}

.status-indicator {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 0.9rem;
}

.status-dot {
    width: 8px;
    height: 8px;
    background: var(--success);
    border-radius: 50%;
    animation: pulse 2s infinite;
}

@keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.5; }
}

/* Messages area */
.messages-area {
    flex-grow: 1;
    padding: 20px;
    overflow-y: auto;
    scroll-behavior: smooth;
    background: var(--light);
}

/* Messages styling */
.message {
    margin: 16px 0;
    animation: messageSlide 0.4s ease-out;
}

@keyframes messageSlide {
    from {
        opacity: 0;
        transform: translateY(20px) scale(0.95);
    }
    to {
        opacity: 1;
        transform: translateY(0) scale(1);
    }
}

.message-user {
    display: flex;
    justify-content: flex-end;
}

.message-bot {
    display: flex;
    justify-content: flex-start;
    align-items: flex-start;
    gap: 12px;
}

.message-content-user {
    background: linear-gradient(135deg, var(--primary), var(--primary-dark));
    color: var(--white);
    padding: 16px 20px;
    border-radius: 20px 20px 4px 20px;
    max-width: 70%;
    box-shadow: var(--shadow);
    position: relative;
    word-wrap: break-word;
}

.message-content-bot {
    background: var(--white);
    color: var(--dark);
    padding: 16px 20px;
    border-radius: 20px 20px 20px 4px;
    max-width: 70%;
    box-shadow: var(--shadow);
    border: 1px solid rgba(0, 0, 0, 0.05);
    position: relative;
    word-wrap: break-word;
}

.bot-avatar {
    width: 36px;
    height: 36px;
    background: linear-gradient(135deg, var(--secondary), var(--primary));
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    color: var(--white);
    font-weight: 600;
    font-size: 0.9rem;
    flex-shrink: 0;
    margin-top: 4px;
}

.message-meta {
    font-size: 0.75rem;
    opacity: 0.7;
    margin-top: 4px;
}

/* Input area */
.input-area {
    padding: 20px 25px;
    background: var(--white);
    border-top: 1px solid rgba(0, 0, 0, 0.05);
}

/* Boutons modernes */
.modern-button {
    background: linear-gradient(135deg, var(--primary), var(--primary-dark));
    color: var(--white);
    border: none;
    border-radius: var(--border-radius);
    padding: 14px 28px;
    font-weight: 600;
    font-size: 1rem;
    cursor: pointer;
    transition: var(--transition);
    box-shadow: var(--shadow);
    width: 100%;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

.modern-button:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 25px rgba(99, 102, 241, 0.3);
}

.modern-button:active {
    transform: translateY(0);
}

/* Input fields */
.stTextInput > div > div > input {
    border: 2px solid rgba(99, 102, 241, 0.2) !important;
    border-radius: var(--border-radius) !important;
    padding: 14px 16px !important;
    font-size: 1rem !important;
    transition: var(--transition) !important;
    background: var(--white) !important;
}

.stTextInput > div > div > input:focus {
    border-color: var(--primary) !important;
    box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.1) !important;
}

.stSelectbox > div > div > select {
    border: 2px solid rgba(99, 102, 241, 0.2) !important;
    border-radius: var(--border-radius) !important;
    padding: 14px 16px !important;
    font-size: 1rem !important;
    background: var(--white) !important;
}

/* Chat input spécial */
.stChatInput > div {
    border-radius: 50px !important;
    border: 2px solid rgba(99, 102, 241, 0.2) !important;
    box-shadow: var(--shadow) !important;
    background: var(--white) !important;
}

.stChatInput > div > textarea {
    border: none !important;
    padding: 16px 20px !important;
    font-size: 1rem !important;
    resize: none !important;
}

/* Loading animation */
.loading-dots {
    display: inline-flex;
    align-items: center;
    gap: 4px;
}

.loading-dots span {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: var(--gray);
    animation: loading 1.4s ease-in-out infinite both;
}

.loading-dots span:nth-child(1) { animation-delay: -0.32s; }
.loading-dots span:nth-child(2) { animation-delay: -0.16s; }

@keyframes loading {
    0%, 80%, 100% { transform: scale(0.8); opacity: 0.5; }
    40% { transform: scale(1); opacity: 1; }
}

/* Typing indicator */
.typing-indicator {
    background: var(--white);
    padding: 16px 20px;
    border-radius: 20px 20px 20px 4px;
    box-shadow: var(--shadow);
    border: 1px solid rgba(0, 0, 0, 0.05);
    margin: 16px 0;
    display: flex;
    align-items: center;
    gap: 10px;
    animation: messageSlide 0.4s ease-out;
}

/* Responsive - version compacte */
@media (max-width: 768px) {
    .main-container {
        padding: 5px;
    }
    
    .login-card {
        padding: 20px 25px;
        margin: 5px;
        max-width: 350px;
    }
    
    .login-title {
        font-size: 1.8rem;
    }
    
    .login-subtitle {
        font-size: 0.9rem;
        margin-bottom: 15px;
    }
    
    .chat-container {
        max-height: 85vh;
    }
    
    .message-content-user,
    .message-content-bot {
        max-width: 85%;
    }
    
    .chat-header {
        padding: 16px 20px;
    }
    
    .input-area {
        padding: 16px 20px;
    }
}

/* Scrollbar personnalisée */
.messages-area::-webkit-scrollbar {
    width: 4px;
}

.messages-area::-webkit-scrollbar-track {
    background: transparent;
}

.messages-area::-webkit-scrollbar-thumb {
    background: rgba(99, 102, 241, 0.3);
    border-radius: 2px;
}

.messages-area::-webkit-scrollbar-thumb:hover {
    background: rgba(99, 102, 241, 0.5);
}

/* Dark mode toggle (optionnel) */
.theme-toggle {
    background: rgba(255, 255, 255, 0.2);
    border: none;
    border-radius: 8px;
    padding: 8px;
    color: var(--white);
    cursor: pointer;
    transition: var(--transition);
}

.theme-toggle:hover {
    background: rgba(255, 255, 255, 0.3);
}

/* Particules d'arrière-plan (optionnel) */
.particles {
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    pointer-events: none;
    z-index: -1;
}

/* Animation de saisie */
.stChatInput > div:focus-within {
    transform: translateY(-2px);
    box-shadow: 0 8px 25px rgba(99, 102, 241, 0.2) !important;
}
</style>
""", unsafe_allow_html=True)

# ---------------- SESSION STATE OPTIMISÉ ----------------
if "chat" not in st.session_state:
    st.session_state.chat = []

if "nom_utilisateur" not in st.session_state:
    st.session_state.nom_utilisateur = None

if "metier_utilisateur" not in st.session_state:
    st.session_state.metier_utilisateur = None

if "is_typing" not in st.session_state:
    st.session_state.is_typing = False

if "last_message_time" not in st.session_state:
    st.session_state.last_message_time = 0

# ---------------- FONCTIONS UTILITAIRES ----------------
def format_timestamp(timestamp):
    """Formate le timestamp en heure lisible"""
    return datetime.fromtimestamp(timestamp).strftime("%H:%M")

def get_bot_avatar_emoji(metier):
    """Retourne un emoji pour l'avatar du bot selon le métier"""
    emojis = {
        "Étudiant": "🎓",
        "Médecin": "⚕️",
        "Ingénieur": "⚙️",
        "Professeur": "📚",
        "Entrepreneur": "💼",
        "Développeur": "💻",
        "Chercheur": "🔬",
        "Autre": "🤖"
    }
    return emojis.get(metier, "🤖")

# ---------------- PAGE DE LOGIN MODERNE ----------------
if not st.session_state.nom_utilisateur or not st.session_state.metier_utilisateur:
    st.markdown("""
    <div class="login-container">
        <div class="login-card">
            <h1 class="login-title">BotLink Pro 🚀</h1>
            <p class="login-subtitle">Votre assistant IA personnalisé de nouvelle génération</p>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Conteneur pour les inputs
    with st.container():
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            nom = st.text_input("Prénom", placeholder="✨ Votre prénom", key="nom_input", label_visibility="hidden")
            
            metier = st.selectbox(
                "Métier",
                ["", "🎓 Étudiant", "⚕️ Médecin", "⚙️ Ingénieur", "📚 Professeur", 
                 "💼 Entrepreneur", "💻 Développeur", "🔬 Chercheur", "🌟 Autre"],
                key="metier_input",
                label_visibility="hidden"
            )
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            if st.button("🚀 Lancer la conversation", key="start_chat", use_container_width=True):
                if nom and metier:
                    st.session_state.nom_utilisateur = nom
                    st.session_state.metier_utilisateur = metier.split(" ", 1)[1] if " " in metier else metier
                    st.rerun()
                else:
                    st.error("⚠️ Veuillez remplir tous les champs")
    
    st.stop()

# ---------------- PAGE DE CHAT MODERNE ----------------
nom = st.session_state.nom_utilisateur
metier = st.session_state.metier_utilisateur
bot_emoji = get_bot_avatar_emoji(metier)

# Header du chat
st.markdown(f"""
<div class="chat-container">
    <div class="chat-header">
        <div>
            <h1>💬 BotLink Pro - Expert {metier}</h1>
        </div>
        <div class="status-indicator">
            <div class="status-dot"></div>
            <span>En ligne</span>
        </div>
    </div>
    <div class="messages-area" id="messages-container">
""", unsafe_allow_html=True)

# Affichage des messages avec style moderne
for i, (role, auteur, texte) in enumerate(st.session_state.chat):
    timestamp = format_timestamp(time.time() - (len(st.session_state.chat) - i) * 30)
    
    if role == "user":
        st.markdown(f"""
        <div class="message message-user">
            <div class="message-content-user">
                <strong>{auteur}</strong>
                <div>{texte}</div>
                <div class="message-meta">{timestamp}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="message message-bot">
            <div class="bot-avatar">{bot_emoji}</div>
            <div class="message-content-bot">
                <strong>BotLink Pro</strong>
                <div>{texte}</div>
                <div class="message-meta">{timestamp}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

# Indicateur de frappe si l'IA tape
if st.session_state.is_typing:
    st.markdown(f"""
    <div class="message message-bot">
        <div class="bot-avatar">{bot_emoji}</div>
        <div class="typing-indicator">
            <strong>BotLink Pro</strong> est en train d'écrire
            <div class="loading-dots">
                <span></span>
                <span></span>
                <span></span>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

# Fermeture de la div messages-area et ajout de la zone d'input
st.markdown("""
    </div>
    <div class="input-area">
""", unsafe_allow_html=True)

message = st.chat_input(f"💭 Écrivez votre message, {nom}...")

# Fermeture des divs
st.markdown('</div></div>', unsafe_allow_html=True)

# Traitement des messages avec optimisations
if message and message.strip():
    current_time = time.time()
    
    # Éviter le spam (limite de 1 message par seconde)
    if current_time - st.session_state.last_message_time > 1:
        st.session_state.last_message_time = current_time
        st.session_state.is_typing = True
        
        # Ajouter le message utilisateur
        ref.push({
            "utilisateur": nom,
            "text": message,
            "duree": int(current_time),
            "type": "user"
        })
        st.session_state.chat.append(("user", nom, message))
        
        # Construire un contexte optimisé pour l'IA
        tous_les_messages = ref.order_by_child("duree").limit_to_last(8).get() or {}
        
        contexte = (
            f"Tu es un assistant IA expert en {metier}, spécialisé et très compétent. "
            f"Tu t'appelles BotLink Pro et tu aides {nom}. "
            f"Réponds de manière précise, professionnelle et engageante. "
            f"Utilise des émojis pertinents et structure tes réponses clairement.\n\n"
            f"Historique récent:\n"
        )
        
        # Ajouter les messages récents au contexte
        for _, m in sorted(tous_les_messages.items(), key=lambda x: x[1].get("duree", 0)):
            if isinstance(m, dict) and all(k in m for k in ["utilisateur", "text"]):
                role = "Utilisateur" if m["utilisateur"] != "IA" else "Assistant"
                contexte += f"{role}: {m['text']}\n"
        
        contexte += f"\nUtilisateur: {message}\nAssistant:"
        
        try:
            # Génération avec l'IA Gemini
            reponse = model.generate_content(
                contexte,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.7,
                    top_p=0.8,
                    top_k=40,
                    max_output_tokens=1024,
                )
            )
            reponse_text = reponse.text.strip()
            
            # Sauvegarder la réponse
            ref.push({
                "utilisateur": "IA",
                "text": reponse_text,
                "duree": int(time.time()),
                "type": "bot"
            })
            
            st.session_state.chat.append(("bot", "BotLink Pro", reponse_text))
            
        except Exception as e:
            if "API_KEY_INVALID" in str(e):
                error_msg = f"❌ Clé API Gemini invalide ! Veuillez configurer une clé API valide dans le code."
            elif "quota" in str(e).lower():
                error_msg = f"⚠️ Quota API dépassé. Veuillez réessayer plus tard."
            else:
                error_msg = f"❌ Erreur technique: {str(e)[:100]}..."
            
            st.session_state.chat.append(("bot", "BotLink Pro", error_msg))
            st.error(error_msg)
            
        finally:
            st.session_state.is_typing = False
            st.rerun()

# JavaScript pour auto-scroll et autres animations
st.markdown("""
<script>
// Auto-scroll vers le bas
function scrollToBottom() {
    const messagesContainer = document.getElementById('messages-container');
    if (messagesContainer) {
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
    }
}

// Appeler le scroll après un petit délai
setTimeout(scrollToBottom, 100);

// Ajouter des effets de focus sur les inputs
document.addEventListener('DOMContentLoaded', function() {
    const inputs = document.querySelectorAll('input, textarea, select');
    inputs.forEach(input => {
        input.addEventListener('focus', function() {
            this.style.transform = 'scale(1.02)';
        });
        input.addEventListener('blur', function() {
            this.style.transform = 'scale(1)';
        });
    });
});

// Animation des messages
const messages = document.querySelectorAll('.message');
messages.forEach((message, index) => {
    message.style.animationDelay = `${index * 0.1}s`;
});
</script>
""", unsafe_allow_html=True)

# ---------------- SIDEBAR AVEC STATISTIQUES (optionnel) ----------------
with st.sidebar:
    st.markdown("### 📊 Statistiques")
    st.metric("Messages envoyés", len([m for m in st.session_state.chat if m[0] == "user"]))
    st.metric("Réponses reçues", len([m for m in st.session_state.chat if m[0] == "bot"]))
    
    if st.button("🔄 Nouvelle conversation"):
        st.session_state.chat = []
        st.session_state.nom_utilisateur = None
        st.session_state.metier_utilisateur = None
        st.rerun()
    
    st.markdown("---")
    st.markdown("### ⚙️ Paramètres")
    st.markdown(f"👤 **Utilisateur:** {nom}")
    st.markdown(f"💼 **Domaine:** {metier}")
    st.markdown(f"🤖 **Assistant:** BotLink Pro")