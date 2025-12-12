"""
Entraînement du modèle de classification de sentiments avec Word2Vec
"""
import os
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
from gensim.models import Word2Vec
import joblib
import warnings
warnings.filterwarnings('ignore')

from preprocess import load_and_preprocess_data

class SentimentClassifier:
    """Classificateur de sentiments avec Word2Vec"""
    
    def __init__(self, vector_size=100, window=5, min_count=2):
        """
        Args:
            vector_size: dimension des vecteurs Word2Vec
            window: taille de la fenêtre de contexte
            min_count: fréquence minimale d'un mot
        """
        self.vector_size = vector_size
        self.window = window
        self.min_count = min_count
        self.word2vec_model = None
        self.classifier = None
    
    def train_word2vec(self, sentences):
        """
        Entraîne le modèle Word2Vec
        
        Args:
            sentences: liste de listes de tokens
        """
        print(f"\n🧠 Entraînement du modèle Word2Vec...")
        print(f"   - Dimension des vecteurs: {self.vector_size}")
        print(f"   - Fenêtre de contexte: {self.window}")
        print(f"   - Fréquence minimale: {self.min_count}")
        
        self.word2vec_model = Word2Vec(
            sentences=sentences,
            vector_size=self.vector_size,
            window=self.window,
            min_count=self.min_count,
            workers=4,
            epochs=10,
            sg=1  # Skip-gram
        )
        
        print(f"✅ Word2Vec entraîné - Vocabulaire: {len(self.word2vec_model.wv)} mots")
    
    def sentence_to_vector(self, tokens):
        """
        Convertit une liste de tokens en vecteur moyen
        
        Args:
            tokens: liste de tokens
        
        Returns:
            vecteur numpy de dimension vector_size
        """
        vectors = []
        for token in tokens:
            if token in self.word2vec_model.wv:
                vectors.append(self.word2vec_model.wv[token])
        
        if len(vectors) > 0:
            return np.mean(vectors, axis=0)
        else:
            return np.zeros(self.vector_size)
    
    def prepare_features(self, df):
        """
        Prépare les features pour l'entraînement
        
        Args:
            df: DataFrame avec colonne 'tokens'
        
        Returns:
            X: matrice de features
            y: labels
        """
        print("\n🔄 Conversion des tweets en vecteurs...")
        X = np.array([self.sentence_to_vector(tokens) for tokens in df['tokens']])
        y = df['sentiment'].values
        
        print(f"✅ Features préparées - Shape: {X.shape}")
        return X, y
    
    def train_classifier(self, X_train, y_train, model_type='random_forest'):
        """
        Entraîne le classificateur
        
        Args:
            X_train: features d'entraînement
            y_train: labels d'entraînement
            model_type: 'random_forest' ou 'logistic_regression'
        """
        print(f"\n🎯 Entraînement du classificateur ({model_type})...")
        
        if model_type == 'random_forest':
            self.classifier = RandomForestClassifier(
                n_estimators=100,
                max_depth=20,
                random_state=42,
                n_jobs=-1
            )
        else:
            self.classifier = LogisticRegression(
                max_iter=1000,
                random_state=42,
                n_jobs=-1
            )
        
        self.classifier.fit(X_train, y_train)
        print(f"✅ Classificateur entraîné")
    
    def evaluate(self, X_test, y_test):
        """Évalue le modèle"""
        print("\n📊 Évaluation du modèle...")
        
        y_pred = self.classifier.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        
        print(f"\n🎯 Précision: {accuracy:.4f} ({accuracy*100:.2f}%)")
        print("\n📋 Rapport de classification:")
        print(classification_report(y_test, y_pred))
        
        print("\n📊 Matrice de confusion:")
        cm = confusion_matrix(y_test, y_pred)
        print(cm)
        
        return accuracy
    
    def predict(self, tokens):
        """
        Prédit le sentiment d'un tweet
        
        Args:
            tokens: liste de tokens
        
        Returns:
            sentiment, probabilities
        """
        vector = self.sentence_to_vector(tokens)
        vector = vector.reshape(1, -1)
        
        sentiment = self.classifier.predict(vector)[0]
        probabilities = self.classifier.predict_proba(vector)[0]
        
        return sentiment, probabilities
    
    def save_models(self, models_dir='models'):
        """Sauvegarde les modèles"""
        os.makedirs(models_dir, exist_ok=True)
        
        # Sauvegarder Word2Vec
        w2v_path = os.path.join(models_dir, 'word2vec.model')
        self.word2vec_model.save(w2v_path)
        print(f"✅ Word2Vec sauvegardé: {w2v_path}")
        
        # Sauvegarder le classificateur
        clf_path = os.path.join(models_dir, 'classifier.joblib')
        joblib.dump(self.classifier, clf_path)
        print(f"✅ Classificateur sauvegardé: {clf_path}")
    
    def load_models(self, models_dir='models'):
        """Charge les modèles"""
        # Charger Word2Vec
        w2v_path = os.path.join(models_dir, 'word2vec.model')
        self.word2vec_model = Word2Vec.load(w2v_path)
        print(f"✅ Word2Vec chargé: {w2v_path}")
        
        # Charger le classificateur
        clf_path = os.path.join(models_dir, 'classifier.joblib')
        self.classifier = joblib.load(clf_path)
        print(f"✅ Classificateur chargé: {clf_path}")


def train_model():
    """Fonction principale d'entraînement"""
    print("="*80)
    print("🚀 ENTRAÎNEMENT DU MODÈLE DE CLASSIFICATION DE SENTIMENTS")
    print("="*80)
    
    # Charger et prétraiter les données
    df = load_and_preprocess_data('Tweets.csv')
    
    # Initialiser le classificateur
    model = SentimentClassifier(vector_size=100, window=5, min_count=2)
    
    # Entraîner Word2Vec
    model.train_word2vec(df['tokens'].tolist())
    
    # Préparer les features
    X, y = model.prepare_features(df)
    
    # Split train/test
    print("\n📊 Split des données...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    print(f"   - Train: {len(X_train)} échantillons")
    print(f"   - Test: {len(X_test)} échantillons")
    
    # Entraîner le classificateur
    model.train_classifier(X_train, y_train, model_type='random_forest')
    
    # Évaluer
    accuracy = model.evaluate(X_test, y_test)
    
    # Sauvegarder
    print("\n💾 Sauvegarde des modèles...")
    model.save_models()
    
    # Test de prédiction
    print("\n" + "="*80)
    print("🧪 TEST DE PRÉDICTION")
    print("="*80)
    
    test_tweets = [
        "I love this amazing product! It's fantastic!",
        "This is terrible. I hate it so much.",
        "It's okay, nothing special.",
    ]
    
    from preprocess import TweetPreprocessor
    preprocessor = TweetPreprocessor()
    
    for tweet in test_tweets:
        tokens = preprocessor.preprocess(tweet)
        sentiment, probs = model.predict(tokens)
        
        print(f"\n📝 Tweet: {tweet}")
        print(f"🎯 Sentiment: {sentiment}")
        print(f"📊 Probabilités:")
        for i, label in enumerate(model.classifier.classes_):
            print(f"   - {label}: {probs[i]:.4f}")
    
    print("\n" + "="*80)
    print(f"✅ ENTRAÎNEMENT TERMINÉ - Précision: {accuracy*100:.2f}%")
    print("="*80)


if __name__ == "__main__":
    train_model()
