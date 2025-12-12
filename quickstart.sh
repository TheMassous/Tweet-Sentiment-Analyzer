#!/bin/bash
# Quick Start Script - Démarrage Rapide Ubuntu WSL

clear
cat << "EOF"
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║     🐦 TWEET SENTIMENT ANALYZER - DÉMARRAGE RAPIDE         ║
║                                                              ║
║     Analyse de Sentiments avec Word Embeddings & ML         ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
EOF

echo ""
echo "🚀 Ce script va configurer et lancer l'application automatiquement"
echo ""

# Couleurs
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Fonction pour afficher des étapes
step() {
    echo -e "${BLUE}▶${NC} $1"
}

success() {
    echo -e "${GREEN}✓${NC} $1"
}

error() {
    echo -e "${RED}✗${NC} $1"
}

warning() {
    echo -e "${YELLOW}!${NC} $1"
}

# Vérifier qu'on est dans le bon dossier
if [ ! -f "Tweets.csv" ]; then
    error "Fichier Tweets.csv non trouvé"
    echo "Assurez-vous d'être dans le dossier /mnt/c/projetTweets"
    echo "Commande: cd /mnt/c/projetTweets"
    exit 1
fi

success "Dossier projet trouvé"

# Menu de démarrage rapide
echo ""
echo "╔══════════════════════════════════════════════════════════════╗"
echo "║  CHOISISSEZ UN MODE DE DÉMARRAGE                             ║"
echo "╚══════════════════════════════════════════════════════════════╝"
echo ""
echo "  1) 🚀 Setup complet (première fois)"
echo "     → Installe tout et entraîne le modèle"
echo ""
echo "  2) 🐳 Docker (production)"
echo "     → Lance avec Docker Compose"
echo ""
echo "  3) 💻 Manuel (développement)"
echo "     → Lance backend + frontend manuellement"
echo ""
echo "  4) 🧪 Tests uniquement"
echo "     → Vérifie l'installation"
echo ""
echo "  5) ❌ Quitter"
echo ""

read -p "Votre choix (1-5): " choice

case $choice in
    1)
        echo ""
        echo "╔══════════════════════════════════════════════════════════════╗"
        echo "║  SETUP COMPLET - PREMIÈRE INSTALLATION                      ║"
        echo "╚══════════════════════════════════════════════════════════════╝"
        echo ""
        
        step "Vérification de Python..."
        if ! command -v python3 &> /dev/null; then
            error "Python 3 non installé"
            echo "Installez avec: sudo apt install python3 python3-pip python3-venv -y"
            exit 1
        fi
        success "Python $(python3 --version) trouvé"
        
        step "Création de l'environnement virtuel..."
        if [ ! -d "venv" ]; then
            python3 -m venv venv
            success "Environnement virtuel créé"
        else
            success "Environnement virtuel existant trouvé"
        fi
        
        step "Activation de l'environnement..."
        source venv/bin/activate
        success "Environnement activé"
        
        step "Installation des dépendances (peut prendre 3-5 min)..."
        pip install --upgrade pip -q
        pip install -r requirements.txt -q
        success "Dépendances installées"
        
        step "Téléchargement des ressources NLTK..."
        python3 << 'PYEOF'
import nltk
nltk.download('punkt', quiet=True)
nltk.download('stopwords', quiet=True)
nltk.download('wordnet', quiet=True)
nltk.download('punkt_tab', quiet=True)
print("✓ Ressources NLTK téléchargées")
PYEOF
        
        step "Entraînement du modèle (5-10 min)..."
        echo ""
        python3 train_model.py
        echo ""
        success "Modèle entraîné avec succès!"
        
        echo ""
        echo "╔══════════════════════════════════════════════════════════════╗"
        echo "║  ✅ SETUP TERMINÉ !                                          ║"
        echo "╚══════════════════════════════════════════════════════════════╝"
        echo ""
        echo "Prochaines étapes:"
        echo "  • Relancez ce script et choisissez l'option 2 (Docker) ou 3 (Manuel)"
        echo "  • Ou lancez manuellement: python3 app.py"
        echo ""
        ;;
        
    2)
        echo ""
        echo "╔══════════════════════════════════════════════════════════════╗"
        echo "║  DÉMARRAGE DOCKER                                            ║"
        echo "╚══════════════════════════════════════════════════════════════╝"
        echo ""
        
        if ! command -v docker &> /dev/null; then
            error "Docker non installé"
            echo ""
            echo "Installation rapide de Docker:"
            echo "  curl -fsSL https://get.docker.com -o get-docker.sh"
            echo "  sudo sh get-docker.sh"
            echo "  sudo usermod -aG docker \$USER"
            echo "  sudo service docker start"
            exit 1
        fi
        
        if ! command -v docker-compose &> /dev/null; then
            error "Docker Compose non installé"
            echo "Installez avec: sudo apt install docker-compose -y"
            exit 1
        fi
        
        step "Démarrage du service Docker..."
        sudo service docker start
        success "Docker démarré"
        
        step "Arrêt des conteneurs existants..."
        docker-compose down 2>/dev/null
        
        step "Construction des images (peut prendre 5-10 min)..."
        docker-compose build
        
        step "Démarrage des conteneurs..."
        docker-compose up -d
        
        echo ""
        success "Application déployée avec Docker!"
        echo ""
        echo "╔══════════════════════════════════════════════════════════════╗"
        echo "║  🌐 ACCÈS À L'APPLICATION                                    ║"
        echo "╚══════════════════════════════════════════════════════════════╝"
        echo ""
        echo "  Frontend:    http://localhost"
        echo "  API Backend: http://localhost:5000"
        echo "  Health:      http://localhost:5000/health"
        echo ""
        echo "╔══════════════════════════════════════════════════════════════╗"
        echo "║  📊 COMMANDES UTILES                                         ║"
        echo "╚══════════════════════════════════════════════════════════════╝"
        echo ""
        echo "  docker-compose logs -f      # Voir les logs"
        echo "  docker-compose ps           # État des conteneurs"
        echo "  docker-compose restart      # Redémarrer"
        echo "  docker-compose down         # Arrêter"
        echo ""
        
        echo "Voulez-vous voir les logs en temps réel ? (o/N)"
        read -n 1 -r
        echo
        if [[ $REPLY =~ ^[Oo]$ ]]; then
            docker-compose logs -f
        fi
        ;;
        
    3)
        echo ""
        echo "╔══════════════════════════════════════════════════════════════╗"
        echo "║  DÉMARRAGE MANUEL                                            ║"
        echo "╚══════════════════════════════════════════════════════════════╝"
        echo ""
        
        if [ ! -d "venv" ]; then
            error "Environnement virtuel non trouvé"
            echo "Lancez d'abord l'option 1 (Setup complet)"
            exit 1
        fi
        
        if [ ! -f "models/classifier.joblib" ]; then
            error "Modèles non entraînés"
            echo "Lancez d'abord l'option 1 (Setup complet)"
            exit 1
        fi
        
        step "Activation de l'environnement virtuel..."
        source venv/bin/activate
        success "Environnement activé"
        
        step "Démarrage du backend..."
        echo ""
        echo "╔══════════════════════════════════════════════════════════════╗"
        echo "║  🌐 Backend démarré sur http://localhost:5000                ║"
        echo "║                                                              ║"
        echo "║  Pour le frontend, ouvrez un NOUVEAU terminal et lancez:    ║"
        echo "║  cd /mnt/c/projetTweets/frontend                            ║"
        echo "║  python3 -m http.server 8080                                ║"
        echo "║                                                              ║"
        echo "║  Puis ouvrez: http://localhost:8080                         ║"
        echo "║                                                              ║"
        echo "║  Appuyez sur Ctrl+C pour arrêter                            ║"
        echo "╚══════════════════════════════════════════════════════════════╝"
        echo ""
        
        python3 app.py
        ;;
        
    4)
        echo ""
        echo "╔══════════════════════════════════════════════════════════════╗"
        echo "║  TESTS DE VÉRIFICATION                                       ║"
        echo "╚══════════════════════════════════════════════════════════════╝"
        echo ""
        
        chmod +x test_install.sh
        ./test_install.sh
        ;;
        
    5)
        echo ""
        echo "À bientôt ! 👋"
        echo ""
        exit 0
        ;;
        
    *)
        error "Choix invalide"
        exit 1
        ;;
esac

echo ""
echo "═══════════════════════════════════════════════════════════════"
echo ""
