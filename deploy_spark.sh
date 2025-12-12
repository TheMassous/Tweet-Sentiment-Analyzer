#!/bin/bash

# =============================================================================
# SCRIPT DE DÉPLOIEMENT - PROJET TWEETS SPARK
# =============================================================================

echo "=================================="
echo "🚀 DÉMARRAGE DU CLUSTER SPARK"
echo "=================================="
echo ""

# Couleurs
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Vérifier si Docker est installé
if ! command -v docker &> /dev/null; then
    echo -e "${RED}❌ Docker n'est pas installé${NC}"
    echo "   Installez Docker Desktop: https://www.docker.com/products/docker-desktop"
    exit 1
fi

# Vérifier si Docker est en cours d'exécution
if ! docker info &> /dev/null; then
    echo -e "${RED}❌ Docker n'est pas démarré${NC}"
    echo "   Démarrez Docker Desktop et réessayez"
    exit 1
fi

echo -e "${GREEN}✅ Docker est opérationnel${NC}"
echo ""

# Vérifier si docker-compose.yml existe
if [ ! -f "docker-compose.yml" ]; then
    echo -e "${RED}❌ docker-compose.yml introuvable${NC}"
    echo "   Assurez-vous d'être dans le dossier du projet"
    exit 1
fi

# Vérifier si Tweets.csv existe
if [ ! -f "Tweets.csv" ]; then
    echo -e "${YELLOW}⚠️  Tweets.csv introuvable${NC}"
    echo "   Le dataset sera nécessaire pour l'analyse"
fi

# Créer les dossiers nécessaires
echo -e "${BLUE}📁 Création des dossiers...${NC}"
mkdir -p spark-data
mkdir -p spark-data/models
mkdir -p spark-notebooks
mkdir -p spark-scripts
echo -e "${GREEN}✅ Dossiers créés${NC}"
echo ""

# Arrêter les conteneurs existants
echo -e "${YELLOW}🛑 Arrêt des conteneurs existants...${NC}"
docker-compose down 2>/dev/null
echo ""

# Construire les images
echo -e "${BLUE}🔨 Construction des images Docker...${NC}"
docker-compose build --no-cache
if [ $? -ne 0 ]; then
    echo -e "${RED}❌ Erreur lors de la construction des images${NC}"
    exit 1
fi
echo -e "${GREEN}✅ Images construites${NC}"
echo ""

# Démarrer les services
echo -e "${BLUE}🚀 Démarrage des services...${NC}"
docker-compose up -d
if [ $? -ne 0 ]; then
    echo -e "${RED}❌ Erreur lors du démarrage des services${NC}"
    exit 1
fi
echo ""

# Attendre que les services soient prêts
echo -e "${YELLOW}⏳ Attente du démarrage des services (30 secondes)...${NC}"
sleep 5

for i in {1..5}; do
    echo -n "."
    sleep 5
done
echo ""
echo ""

# Vérifier l'état des services
echo -e "${BLUE}📊 État des services:${NC}"
docker-compose ps
echo ""

# Vérifier que tous les services sont running
RUNNING_COUNT=$(docker-compose ps | grep "Up" | wc -l)
if [ $RUNNING_COUNT -lt 5 ]; then
    echo -e "${YELLOW}⚠️  Certains services ne sont pas encore démarrés${NC}"
    echo "   Attendez quelques secondes supplémentaires"
else
    echo -e "${GREEN}✅ Tous les services sont opérationnels!${NC}"
fi
echo ""

# Afficher les URLs d'accès
echo "=================================="
echo "🎉 DÉPLOIEMENT TERMINÉ"
echo "=================================="
echo ""
echo -e "${GREEN}Accédez aux interfaces:${NC}"
echo ""
echo -e "  📊 ${BLUE}Jupyter Notebooks:${NC}  http://localhost:8888"
echo -e "  🔥 ${BLUE}Spark Master UI:${NC}    http://localhost:8080"
echo -e "  🌐 ${BLUE}Frontend:${NC}           http://localhost"
echo ""
echo "=================================="
echo "📝 PROCHAINES ÉTAPES"
echo "=================================="
echo ""
echo "1. Ouvrir Jupyter: http://localhost:8888"
echo "2. Naviguer vers 'notebooks/'"
echo "3. Exécuter dans l'ordre:"
echo "   → 01_preprocessing.ipynb"
echo "   → 02_classification.ipynb"
echo "   → 03_visualizations.ipynb"
echo ""
echo "=================================="
echo "🛠️  COMMANDES UTILES"
echo "=================================="
echo ""
echo "  Voir les logs:         docker-compose logs -f"
echo "  Arrêter le cluster:    docker-compose down"
echo "  Redémarrer:            docker-compose restart"
echo ""
echo -e "${GREEN}Bon analyse de données! 🚀${NC}"
echo ""
