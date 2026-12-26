"""
API Flask pour la classification de sentiments de tweets
"""
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
from dotenv import load_dotenv

from train_model import SentimentClassifier
from preprocess import TweetPreprocessor

# Charger les variables d'environnement
load_dotenv()

# Initialiser Flask
app = Flask(__name__)
CORS(app)

# Charger le modèle
print("🔄 Chargement des modèles...")
model = SentimentClassifier()
preprocessor = TweetPreprocessor()

try:
    model.load_models('models')
    print("✅ Modèles chargés avec succès")
except Exception as e:
    print(f"⚠️ Erreur lors du chargement des modèles: {e}")
    print("💡 Veuillez d'abord entraîner le modèle avec: python train_model.py")
    model = None


@app.route('/')
def home():
    """Page d'accueil de l'API"""
    return jsonify({
        'message': 'API de Classification de Sentiments de Tweets',
        'version': '1.0.0',
        'endpoints': {
            'POST /predict': 'Prédire le sentiment d\'un tweet',
            'GET /stats': 'Obtenir les statistiques du dataset',
            'GET /health': 'Vérifier l\'état de l\'API'
        }
    })


@app.route('/health')
def health():
    """Endpoint de santé"""
    return jsonify({
        'status': 'healthy',
        'model_loaded': model is not None
    })


@app.route('/predict', methods=['POST'])
def predict():
    """
    Prédire le sentiment d'un tweet
    
    Body:
    {
        "text": "I love this amazing product!"
    }
    
    Response:
    {
        "sentiment": "positive",
        "confidence": 0.95,
        "probabilities": {
            "positive": 0.95,
            "negative": 0.03,
            "neutral": 0.02
        },
        "original_text": "I love this amazing product!"
    }
    """
    if model is None:
        return jsonify({
            'error': 'Modèle non chargé. Veuillez d\'abord entraîner le modèle.'
        }), 500
    
    try:
        # Récupérer le texte
        data = request.get_json()
        
        if not data or 'text' not in data:
            return jsonify({
                'error': 'Le champ "text" est requis'
            }), 400
        
        text = data['text']
        
        if not text or text.strip() == '':
            return jsonify({
                'error': 'Le texte ne peut pas être vide'
            }), 400
        
        # Prétraiter
        tokens = preprocessor.preprocess(text)
        
        if len(tokens) == 0:
            return jsonify({
                'error': 'Le texte ne contient aucun mot valide après prétraitement'
            }), 400
        
        # Prédire
        sentiment, probabilities = model.predict(tokens)
        
        # Préparer la réponse
        classes = model.classifier.classes_
        probs_dict = {label: float(prob) for label, prob in zip(classes, probabilities)}
        confidence = float(max(probabilities))
        
        response = {
            'sentiment': sentiment,
            'confidence': confidence,
            'probabilities': probs_dict,
            'original_text': text,
            'processed_tokens': tokens
        }
        
        return jsonify(response), 200
    
    except Exception as e:
        return jsonify({
            'error': f'Erreur lors de la prédiction: {str(e)}'
        }), 500


@app.route('/stats', methods=['GET'])
def stats():
    """
    Obtenir les statistiques du dataset
    """
    try:
        import pandas as pd
        
        # Charger le dataset
        df = pd.read_csv('Tweets.csv')
        
        # Calculer les statistiques
        total = len(df)
        distribution = df['sentiment'].value_counts().to_dict()
        
        response = {
            'total_tweets': total,
            'distribution': distribution,
            'percentages': {
                label: round((count / total) * 100, 2)
                for label, count in distribution.items()
            }
        }
        
        return jsonify(response), 200
    
    except Exception as e:
        return jsonify({
            'error': f'Erreur lors du calcul des statistiques: {str(e)}'
        }), 500


@app.route('/batch-predict', methods=['POST'])
def batch_predict():
    """
    Prédire le sentiment de plusieurs tweets
    
    Body:
    {
        "tweets": ["tweet 1", "tweet 2", "tweet 3"]
    }
    """
    if model is None:
        return jsonify({
            'error': 'Modèle non chargé'
        }), 500
    
    try:
        data = request.get_json()
        
        if not data or 'tweets' not in data:
            return jsonify({
                'error': 'Le champ "tweets" est requis'
            }), 400
        
        tweets = data['tweets']
        
        if not isinstance(tweets, list):
            return jsonify({
                'error': 'Le champ "tweets" doit être une liste'
            }), 400
        
        results = []
        
        for text in tweets:
            try:
                tokens = preprocessor.preprocess(text)
                
                if len(tokens) == 0:
                    results.append({
                        'text': text,
                        'error': 'Texte invalide'
                    })
                    continue
                
                sentiment, probabilities = model.predict(tokens)
                classes = model.classifier.classes_
                probs_dict = {label: float(prob) for label, prob in zip(classes, probabilities)}
                
                results.append({
                    'text': text,
                    'sentiment': sentiment,
                    'confidence': float(max(probabilities)),
                    'probabilities': probs_dict
                })
            
            except Exception as e:
                results.append({
                    'text': text,
                    'error': str(e)
                })
        
        return jsonify({
            'results': results,
            'total': len(tweets),
            'successful': len([r for r in results if 'sentiment' in r])
        }), 200
    
    except Exception as e:
        return jsonify({
            'error': f'Erreur: {str(e)}'
        }), 500


if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('FLASK_ENV') == 'development'
    app.run(host='0.0.0.0', port=port, debug=debug)
