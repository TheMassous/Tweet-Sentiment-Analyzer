#!/bin/bash

# Script pour arrêter l'application

echo "🛑 Arrêt de l'application..."

# Arrêter Docker Compose
if command -v docker-compose &> /dev/null; then
    echo "Arrêt des conteneurs Docker..."
    docker-compose down
fi

# Arrêter le backend manuel si PID existe
if [ -f "backend.pid" ]; then
    PID=$(cat backend.pid)
    if kill -0 $PID 2>/dev/null; then
        echo "Arrêt du backend (PID: $PID)..."
        kill $PID
        rm backend.pid
    fi
fi

echo "✅ Application arrêtée"
