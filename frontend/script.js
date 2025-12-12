/**
 * Script JavaScript pour l'interface d'analyse de sentiments
 */

// Configuration de l'API
const API_URL = 'http://localhost:5000';

// Éléments du DOM
const tweetInput = document.getElementById('tweetInput');
const charCount = document.getElementById('charCount');
const predictBtn = document.getElementById('predictBtn');
const clearBtn = document.getElementById('clearBtn');
const resultSection = document.getElementById('resultSection');
const loadingSection = document.getElementById('loadingSection');
const errorSection = document.getElementById('errorSection');
const errorMessage = document.getElementById('errorMessage');

// Éléments de résultat
const sentimentBadge = document.getElementById('sentimentBadge');
const badgeIcon = document.getElementById('badgeIcon');
const sentimentText = document.getElementById('sentimentText');
const confidenceValue = document.getElementById('confidenceValue');
const confidenceProgress = document.getElementById('confidenceProgress');
const probPositive = document.getElementById('probPositive');
const probNeutral = document.getElementById('probNeutral');
const probNegative = document.getElementById('probNegative');
const probPositiveValue = document.getElementById('probPositiveValue');
const probNeutralValue = document.getElementById('probNeutralValue');
const probNegativeValue = document.getElementById('probNegativeValue');

// Éléments de statistiques
const totalTweets = document.getElementById('totalTweets');
const positiveTweets = document.getElementById('positiveTweets');
const neutralTweets = document.getElementById('neutralTweets');
const negativeTweets = document.getElementById('negativeTweets');

// Compteur de caractères
tweetInput.addEventListener('input', () => {
    const count = tweetInput.value.length;
    charCount.textContent = count;
    
    if (count > 280) {
        charCount.style.color = 'var(--negative-color)';
    } else if (count > 250) {
        charCount.style.color = 'var(--neutral-color)';
    } else {
        charCount.style.color = 'var(--text-secondary)';
    }
});

// Bouton d'effacement
clearBtn.addEventListener('click', () => {
    tweetInput.value = '';
    charCount.textContent = '0';
    charCount.style.color = 'var(--text-secondary)';
    hideAllSections();
});

// Bouton de prédiction
predictBtn.addEventListener('click', async () => {
    const text = tweetInput.value.trim();
    
    if (!text) {
        showError('Veuillez entrer un tweet à analyser');
        return;
    }
    
    if (text.length > 280) {
        showError('Le tweet ne peut pas dépasser 280 caractères');
        return;
    }
    
    await predictSentiment(text);
});

// Entrée avec la touche Entrée (Ctrl+Enter)
tweetInput.addEventListener('keydown', (e) => {
    if (e.ctrlKey && e.key === 'Enter') {
        predictBtn.click();
    }
});

// Fonction de prédiction
async function predictSentiment(text) {
    hideAllSections();
    loadingSection.classList.remove('hidden');
    
    try {
        const response = await fetch(`${API_URL}/predict`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ text })
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || 'Erreur lors de la prédiction');
        }
        
        const data = await response.json();
        displayResult(data);
        
    } catch (error) {
        console.error('Erreur:', error);
        showError(error.message || 'Impossible de se connecter à l\'API. Assurez-vous que le serveur est démarré.');
    } finally {
        loadingSection.classList.add('hidden');
    }
}

// Afficher les résultats
function displayResult(data) {
    const sentiment = data.sentiment;
    const confidence = data.confidence;
    const probabilities = data.probabilities;
    
    // Icônes et couleurs selon le sentiment
    const sentimentConfig = {
        'positive': { icon: '😊', text: 'Positif', class: 'positive' },
        'negative': { icon: '😢', text: 'Négatif', class: 'negative' },
        'neutral': { icon: '😐', text: 'Neutre', class: 'neutral' }
    };
    
    const config = sentimentConfig[sentiment];
    
    // Mettre à jour le badge
    sentimentBadge.className = `sentiment-badge ${config.class}`;
    badgeIcon.textContent = config.icon;
    sentimentText.textContent = config.text;
    
    // Mettre à jour la confiance
    const confidencePercent = Math.round(confidence * 100);
    confidenceValue.textContent = `${confidencePercent}%`;
    confidenceProgress.style.width = `${confidencePercent}%`;
    
    // Mettre à jour les probabilités
    const posProb = Math.round((probabilities.positive || 0) * 100);
    const neuProb = Math.round((probabilities.neutral || 0) * 100);
    const negProb = Math.round((probabilities.negative || 0) * 100);
    
    probPositive.style.width = `${posProb}%`;
    probNeutral.style.width = `${neuProb}%`;
    probNegative.style.width = `${negProb}%`;
    
    probPositiveValue.textContent = `${posProb}%`;
    probNeutralValue.textContent = `${neuProb}%`;
    probNegativeValue.textContent = `${negProb}%`;
    
    // Afficher la section de résultat
    resultSection.classList.remove('hidden');
}

// Afficher une erreur
function showError(message) {
    hideAllSections();
    errorMessage.textContent = message;
    errorSection.classList.remove('hidden');
    
    // Cacher l'erreur après 5 secondes
    setTimeout(() => {
        errorSection.classList.add('hidden');
    }, 5000);
}

// Cacher toutes les sections
function hideAllSections() {
    resultSection.classList.add('hidden');
    loadingSection.classList.add('hidden');
    errorSection.classList.add('hidden');
}

// Charger les statistiques
async function loadStats() {
    try {
        const response = await fetch(`${API_URL}/stats`);
        
        if (!response.ok) {
            throw new Error('Erreur lors du chargement des statistiques');
        }
        
        const data = await response.json();
        
        // Mettre à jour les statistiques
        totalTweets.textContent = data.total_tweets.toLocaleString();
        
        const dist = data.distribution;
        positiveTweets.textContent = `${(dist.positive || 0).toLocaleString()} (${data.percentages.positive}%)`;
        neutralTweets.textContent = `${(dist.neutral || 0).toLocaleString()} (${data.percentages.neutral}%)`;
        negativeTweets.textContent = `${(dist.negative || 0).toLocaleString()} (${data.percentages.negative}%)`;
        
    } catch (error) {
        console.error('Erreur lors du chargement des statistiques:', error);
        totalTweets.textContent = 'Erreur';
        positiveTweets.textContent = '-';
        neutralTweets.textContent = '-';
        negativeTweets.textContent = '-';
    }
}

// Exemples de tweets
const exampleButtons = document.querySelectorAll('.btn-example');
exampleButtons.forEach(button => {
    button.addEventListener('click', () => {
        const card = button.closest('.example-card');
        const text = card.dataset.text;
        tweetInput.value = text;
        charCount.textContent = text.length;
        
        // Scroller vers le haut
        window.scrollTo({ top: 0, behavior: 'smooth' });
        
        // Focus sur l'input
        tweetInput.focus();
    });
});

// Vérifier l'état de l'API
async function checkAPIHealth() {
    try {
        const response = await fetch(`${API_URL}/health`);
        
        if (!response.ok) {
            throw new Error('API non disponible');
        }
        
        const data = await response.json();
        
        if (!data.model_loaded) {
            showError('Le modèle n\'est pas encore chargé. Veuillez entraîner le modèle avec: python train_model.py');
        } else {
            console.log('✅ API prête et modèle chargé');
        }
        
    } catch (error) {
        console.error('⚠️ Erreur de connexion à l\'API:', error);
        showError('Impossible de se connecter à l\'API. Assurez-vous que le serveur Flask est démarré (python app.py)');
    }
}

// Animation des particules (optionnel - amélioration visuelle)
function createParticles() {
    const particles = document.querySelector('.particles');
    
    // Créer des points lumineux aléatoires
    for (let i = 0; i < 50; i++) {
        const particle = document.createElement('div');
        particle.style.position = 'absolute';
        particle.style.width = Math.random() * 3 + 1 + 'px';
        particle.style.height = particle.style.width;
        particle.style.background = 'rgba(102, 126, 234, 0.5)';
        particle.style.borderRadius = '50%';
        particle.style.left = Math.random() * 100 + '%';
        particle.style.top = Math.random() * 100 + '%';
        particle.style.animation = `twinkle ${Math.random() * 3 + 2}s ease-in-out infinite`;
        particles.appendChild(particle);
    }
}

// Animation de scintillement
const style = document.createElement('style');
style.textContent = `
    @keyframes twinkle {
        0%, 100% { opacity: 0; }
        50% { opacity: 1; }
    }
`;
document.head.appendChild(style);

// Initialisation au chargement de la page
document.addEventListener('DOMContentLoaded', () => {
    console.log('🚀 Application chargée');
    
    // Vérifier l'API
    checkAPIHealth();
    
    // Charger les statistiques
    loadStats();
    
    // Créer les particules
    createParticles();
    
    // Message de bienvenue
    console.log('%c🐦 Tweet Sentiment Analyzer', 'color: #1DA1F2; font-size: 20px; font-weight: bold;');
    console.log('%cPowered by Word2Vec & Machine Learning', 'color: #8899A6; font-size: 14px;');
});

// Rafraîchir les stats toutes les 30 secondes
setInterval(loadStats, 30000);

// Gestion des erreurs réseau globales
window.addEventListener('online', () => {
    console.log('✅ Connexion réseau rétablie');
    checkAPIHealth();
});

window.addEventListener('offline', () => {
    console.log('⚠️ Connexion réseau perdue');
    showError('Connexion réseau perdue');
});
