#!/bin/bash

# Script de test pour vérifier l'installation

echo "🧪 Tests de vérification de l'installation"
echo "=========================================="

ERRORS=0

# Test 1 : Vérifier la structure des fichiers
echo ""
echo "📁 Test 1 : Structure des fichiers"
FILES=(
    "Tweets.csv"
    "requirements.txt"
    "preprocess.py"
    "train_model.py"
    "app.py"
    "docker-compose.yml"
    "Dockerfile.backend"
    "Dockerfile.frontend"
    "frontend/index.html"
    "frontend/style.css"
    "frontend/script.js"
)

for file in "${FILES[@]}"; do
    if [ -f "$file" ]; then
        echo "  ✅ $file"
    else
        echo "  ❌ $file - MANQUANT"
        ERRORS=$((ERRORS + 1))
    fi
done

# Test 2 : Vérifier Python et les modules
echo ""
echo "🐍 Test 2 : Environnement Python"

if command -v python3 &> /dev/null; then
    echo "  ✅ Python3 installé"
    
    if [ -d "venv" ]; then
        echo "  ✅ Environnement virtuel créé"
        source venv/bin/activate
        
        # Tester les imports
        MODULES=("flask" "pandas" "numpy" "sklearn" "nltk" "gensim")
        for module in "${MODULES[@]}"; do
            if python3 -c "import $module" 2>/dev/null; then
                echo "  ✅ Module $module"
            else
                echo "  ❌ Module $module - NON INSTALLÉ"
                ERRORS=$((ERRORS + 1))
            fi
        done
    else
        echo "  ⚠️  Environnement virtuel non créé"
    fi
else
    echo "  ❌ Python3 non installé"
    ERRORS=$((ERRORS + 1))
fi

# Test 3 : Vérifier les modèles
echo ""
echo "🧠 Test 3 : Modèles ML"

if [ -d "models" ]; then
    echo "  ✅ Dossier models existe"
    
    if [ -f "models/classifier.joblib" ]; then
        echo "  ✅ Classifier entraîné"
    else
        echo "  ⚠️  Classifier non entraîné (exécutez: python3 train_model.py)"
    fi
    
    if [ -f "models/word2vec.model" ]; then
        echo "  ✅ Word2Vec entraîné"
    else
        echo "  ⚠️  Word2Vec non entraîné (exécutez: python3 train_model.py)"
    fi
else
    echo "  ℹ️  Dossier models sera créé lors de l'entraînement"
fi

# Test 4 : Docker
echo ""
echo "🐳 Test 4 : Docker"

if command -v docker &> /dev/null; then
    echo "  ✅ Docker installé"
    
    if command -v docker-compose &> /dev/null; then
        echo "  ✅ Docker Compose installé"
        
        # Vérifier si Docker fonctionne
        if docker ps &> /dev/null; then
            echo "  ✅ Docker daemon actif"
        else
            echo "  ⚠️  Docker daemon non actif (exécutez: sudo service docker start)"
        fi
    else
        echo "  ⚠️  Docker Compose non installé"
    fi
else
    echo "  ℹ️  Docker non installé (optionnel)"
fi

# Test 5 : Test API (si backend est lancé)
echo ""
echo "🌐 Test 5 : API Backend"

if curl -s http://localhost:5000/health > /dev/null 2>&1; then
    echo "  ✅ Backend accessible sur http://localhost:5000"
    
    HEALTH=$(curl -s http://localhost:5000/health)
    if echo "$HEALTH" | grep -q "healthy"; then
        echo "  ✅ API en bonne santé"
    fi
else
    echo "  ℹ️  Backend non démarré (normal si pas encore lancé)"
fi

# Résumé
echo ""
echo "=========================================="
if [ $ERRORS -eq 0 ]; then
    echo "✅ Tous les tests sont passés !"
    echo "🚀 Prêt pour le déploiement"
    echo ""
    echo "Prochaines étapes :"
    echo "  1. Si modèles non entraînés : python3 train_model.py"
    echo "  2. Lancer avec Docker : docker-compose up -d"
    echo "  3. Ou manuel : python3 app.py"
else
    echo "⚠️  $ERRORS erreur(s) détectée(s)"
    echo "Consultez le GUIDE_UBUNTU.md pour la résolution"
fi
echo "=========================================="
