#!/bin/bash

# =============================================================================
# SCRIPT D'ARRÊT - PROJET TWEETS SPARK
# =============================================================================

echo "=================================="
echo "🛑 ARRÊT DU CLUSTER SPARK"
echo "=================================="
echo ""

# Couleurs
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Afficher l'état actuel
echo -e "${YELLOW}📊 État actuel des services:${NC}"
docker-compose ps
echo ""

# Demander confirmation
read -p "Voulez-vous arrêter tous les services? (o/n) " -n 1 -r
echo ""

if [[ ! $REPLY =~ ^[Oo]$ ]]; then
    echo -e "${YELLOW}⚠️  Arrêt annulé${NC}"
    exit 0
fi

# Arrêter les services
echo -e "${BLUE}🛑 Arrêt des services en cours...${NC}"
docker-compose down

if [ $? -eq 0 ]; then
    echo ""
    echo -e "${GREEN}✅ Tous les services sont arrêtés${NC}"
    echo ""
    
    # Proposer de supprimer les volumes
    read -p "Voulez-vous aussi supprimer les données (volumes)? (o/n) " -n 1 -r
    echo ""
    
    if [[ $REPLY =~ ^[Oo]$ ]]; then
        docker-compose down -v
        echo -e "${GREEN}✅ Volumes supprimés${NC}"
    fi
else
    echo ""
    echo -e "${RED}❌ Erreur lors de l'arrêt des services${NC}"
    exit 1
fi

echo ""
echo "=================================="
echo "Pour redémarrer:"
echo "  ./deploy_spark.sh"
echo "=================================="
echo ""
