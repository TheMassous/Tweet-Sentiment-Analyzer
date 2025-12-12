#!/bin/bash

# Script de déploiement complet pour Ubuntu WSL
# Ce script configure et lance l'application d'analyse de sentiments de tweets

set -e  # Arrêter en cas d'erreur

echo "=========================================="
echo "🐦 DÉPLOIEMENT - TWEET SENTIMENT ANALYZER"
echo "=========================================="

# Couleurs pour les messages
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Fonction pour afficher des messages
print_step() {
    echo -e "${BLUE}[ÉTAPE]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[✓]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[!]${NC} $1"
}

print_error() {
    echo -e "${RED}[✗]${NC} $1"
}

# Vérifier si on est sur Ubuntu WSL
print_step "Vérification de l'environnement..."
if grep -qi microsoft /proc/version; then
    print_success "Ubuntu WSL détecté"
else
    print_warning "Ce script est optimisé pour Ubuntu WSL"
fi

# Vérifier les prérequis
print_step "Vérification des prérequis..."

# Vérifier Python
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    print_success "Python installé: $PYTHON_VERSION"
else
    print_error "Python 3 n'est pas installé"
    exit 1
fi

# Vérifier Docker
if command -v docker &> /dev/null; then
    DOCKER_VERSION=$(docker --version)
    print_success "Docker installé: $DOCKER_VERSION"
else
    print_warning "Docker n'est pas installé. Installation recommandée pour le déploiement complet."
fi

# Vérifier Docker Compose
if command -v docker-compose &> /dev/null; then
    COMPOSE_VERSION=$(docker-compose --version)
    print_success "Docker Compose installé: $COMPOSE_VERSION"
fi

echo ""
echo "=========================================="
echo "📦 INSTALLATION DES DÉPENDANCES"
echo "=========================================="

# Créer un environnement virtuel
print_step "Création de l'environnement virtuel..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    print_success "Environnement virtuel créé"
else
    print_success "Environnement virtuel existant trouvé"
fi

# Activer l'environnement virtuel
print_step "Activation de l'environnement virtuel..."
source venv/bin/activate
print_success "Environnement virtuel activé"

# Installer les dépendances
print_step "Installation des dépendances Python..."
pip install --upgrade pip > /dev/null 2>&1
pip install -r requirements.txt
print_success "Dépendances Python installées"

# Télécharger les ressources NLTK
print_step "Téléchargement des ressources NLTK..."
python3 -c "import nltk; nltk.download('punkt', quiet=True); nltk.download('stopwords', quiet=True); nltk.download('wordnet', quiet=True); nltk.download('punkt_tab', quiet=True)"
print_success "Ressources NLTK téléchargées"

echo ""
echo "=========================================="
echo "🧠 ENTRAÎNEMENT DU MODÈLE"
echo "=========================================="

# Vérifier si le modèle existe déjà
if [ -f "models/classifier.joblib" ] && [ -f "models/word2vec.model" ]; then
    print_warning "Modèles existants trouvés"
    read -p "Voulez-vous réentraîner le modèle ? (o/N) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Oo]$ ]]; then
        print_step "Entraînement du modèle..."
        python3 train_model.py
        print_success "Modèle entraîné avec succès"
    else
        print_success "Utilisation des modèles existants"
    fi
else
    print_step "Entraînement du modèle (cela peut prendre plusieurs minutes)..."
    python3 train_model.py
    print_success "Modèle entraîné avec succès"
fi

echo ""
echo "=========================================="
echo "🚀 CHOIX DU MODE DE DÉPLOIEMENT"
echo "=========================================="

echo "Choisissez un mode de déploiement:"
echo "1) 🐳 Docker (Recommandé)"
echo "2) 💻 Manuel (sans Docker)"
echo "3) 🧪 Mode développement"
read -p "Votre choix (1/2/3): " deploy_choice

case $deploy_choice in
    1)
        echo ""
        echo "=========================================="
        echo "🐳 DÉPLOIEMENT AVEC DOCKER"
        echo "=========================================="
        
        if ! command -v docker &> /dev/null || ! command -v docker-compose &> /dev/null; then
            print_error "Docker ou Docker Compose n'est pas installé"
            print_warning "Installez Docker avec: curl -fsSL https://get.docker.com -o get-docker.sh && sh get-docker.sh"
            exit 1
        fi
        
        print_step "Arrêt des conteneurs existants..."
        docker-compose down 2>/dev/null || true
        
        print_step "Construction des images Docker..."
        docker-compose build
        
        print_step "Démarrage des conteneurs..."
        docker-compose up -d
        
        print_success "Application déployée avec Docker!"
        echo ""
        echo "🌐 Accès à l'application:"
        echo "   Frontend: http://localhost"
        echo "   API Backend: http://localhost:5000"
        echo ""
        echo "📊 Commandes utiles:"
        echo "   docker-compose logs -f          # Voir les logs"
        echo "   docker-compose ps               # État des conteneurs"
        echo "   docker-compose down             # Arrêter l'application"
        echo "   docker-compose restart          # Redémarrer"
        ;;
        
    2)
        echo ""
        echo "=========================================="
        echo "💻 DÉPLOIEMENT MANUEL"
        echo "=========================================="
        
        print_step "Démarrage du backend Flask..."
        
        # Créer un script de lancement
        cat > start_backend.sh << 'EOF'
#!/bin/bash
source venv/bin/activate
python3 app.py
EOF
        chmod +x start_backend.sh
        
        # Lancer le backend en arrière-plan
        ./start_backend.sh &
        BACKEND_PID=$!
        
        sleep 3
        
        if kill -0 $BACKEND_PID 2>/dev/null; then
            print_success "Backend démarré (PID: $BACKEND_PID)"
        else
            print_error "Erreur lors du démarrage du backend"
            exit 1
        fi
        
        echo ""
        print_success "Application déployée en mode manuel!"
        echo ""
        echo "🌐 Accès à l'application:"
        echo "   API Backend: http://localhost:5000"
        echo "   Frontend: Ouvrez frontend/index.html dans votre navigateur"
        echo ""
        echo "⚠️  Pour arrêter le backend: kill $BACKEND_PID"
        echo "💾 PID sauvegardé dans: echo $BACKEND_PID > backend.pid"
        echo $BACKEND_PID > backend.pid
        ;;
        
    3)
        echo ""
        echo "=========================================="
        echo "🧪 MODE DÉVELOPPEMENT"
        echo "=========================================="
        
        print_success "Environnement de développement prêt!"
        echo ""
        echo "📝 Commandes disponibles:"
        echo ""
        echo "   # Activer l'environnement virtuel"
        echo "   source venv/bin/activate"
        echo ""
        echo "   # Entraîner/réentraîner le modèle"
        echo "   python3 train_model.py"
        echo ""
        echo "   # Lancer le backend"
        echo "   python3 app.py"
        echo ""
        echo "   # Tester l'API"
        echo "   curl -X POST http://localhost:5000/predict \\"
        echo "        -H 'Content-Type: application/json' \\"
        echo "        -d '{\"text\": \"I love this product!\"}'"
        echo ""
        echo "   # Ouvrir le frontend"
        echo "   # Ouvrez frontend/index.html dans votre navigateur"
        ;;
        
    *)
        print_error "Choix invalide"
        exit 1
        ;;
esac

echo ""
echo "=========================================="
echo "✅ DÉPLOIEMENT TERMINÉ"
echo "=========================================="
echo ""
echo "📚 Documentation complète: README.md"
echo "🐛 En cas de problème, vérifiez les logs"
echo ""
print_success "Bonne analyse de sentiments! 🐦✨"
