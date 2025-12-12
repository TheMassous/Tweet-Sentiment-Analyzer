#!/bin/bash
# Script pour rendre tous les scripts bash exécutables

echo "🔧 Configuration des permissions des scripts..."

chmod +x deploy.sh
echo "✅ deploy.sh"

chmod +x quickstart.sh
echo "✅ quickstart.sh"

chmod +x stop.sh
echo "✅ stop.sh"

chmod +x test_install.sh
echo "✅ test_install.sh"

echo ""
echo "✅ Tous les scripts sont maintenant exécutables!"
echo ""
echo "Vous pouvez maintenant lancer:"
echo "  ./quickstart.sh    # Menu interactif"
echo "  ./deploy.sh        # Déploiement complet"
echo "  ./test_install.sh  # Tests"
echo "  ./stop.sh          # Arrêt"
