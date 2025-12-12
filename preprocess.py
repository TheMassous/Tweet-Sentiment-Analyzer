"""
Prétraitement des tweets pour l'analyse de sentiment
"""
import re
import string
import pandas as pd
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer

# Télécharger les ressources NLTK nécessaires
def download_nltk_resources():
    """Télécharge les ressources NLTK nécessaires"""
    resources = ['punkt', 'stopwords', 'wordnet', 'punkt_tab']
    for resource in resources:
        try:
            nltk.download(resource, quiet=True)
        except Exception:
            pass  # Ignore download errors, resources may already be available

class TweetPreprocessor:
    """Classe pour le prétraitement des tweets"""
    
    def __init__(self):
        download_nltk_resources()
        self.stop_words = set(stopwords.words('english'))
        self.lemmatizer = WordNetLemmatizer()
    
    def clean_tweet(self, text):
        """
        Nettoie un tweet en :
        - Supprimant les URLs
        - Supprimant les mentions (@user)
        - Supprimant les hashtags (#)
        - Supprimant les caractères spéciaux
        - Convertissant en minuscules
        """
        if not isinstance(text, str):
            return ""
        
        # Convertir en minuscules
        text = text.lower()
        
        # Supprimer les URLs
        text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)
        
        # Supprimer les mentions
        text = re.sub(r'@\w+', '', text)
        
        # Supprimer les hashtags
        text = re.sub(r'#\w+', '', text)
        
        # Supprimer les chiffres
        text = re.sub(r'\d+', '', text)
        
        # Supprimer la ponctuation
        text = text.translate(str.maketrans('', '', string.punctuation))
        
        # Supprimer les espaces multiples
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    def tokenize(self, text):
        """Tokenise le texte"""
        try:
            tokens = word_tokenize(text)
            return tokens
        except:
            return text.split()
    
    def remove_stopwords(self, tokens):
        """Supprime les stopwords"""
        return [word for word in tokens if word not in self.stop_words and len(word) > 2]
    
    def lemmatize(self, tokens):
        """Lemmatise les tokens"""
        return [self.lemmatizer.lemmatize(token) for token in tokens]
    
    def preprocess(self, text):
        """
        Pipeline complet de prétraitement
        Returns: liste de tokens nettoyés
        """
        # Nettoyer
        cleaned = self.clean_tweet(text)
        
        # Tokeniser
        tokens = self.tokenize(cleaned)
        
        # Supprimer les stopwords
        tokens = self.remove_stopwords(tokens)
        
        # Lemmatiser
        tokens = self.lemmatize(tokens)
        
        return tokens
    
    def preprocess_to_string(self, text):
        """
        Prétraite et retourne une chaîne de caractères
        """
        tokens = self.preprocess(text)
        return ' '.join(tokens)


def load_and_preprocess_data(csv_path='Tweets.csv', sample_size=None):
    """
    Charge et prétraite le dataset de tweets
    
    Args:
        csv_path: chemin vers le fichier CSV
        sample_size: nombre d'échantillons à charger (None = tout)
    
    Returns:
        DataFrame prétraité
    """
    print(f"📂 Chargement des données depuis {csv_path}...")
    
    # Charger les données
    df = pd.read_csv(csv_path)
    
    if sample_size:
        df = df.sample(n=min(sample_size, len(df)), random_state=42)
    
    print(f"✅ {len(df)} tweets chargés")
    
    # Afficher la distribution des classes
    print("\n📊 Distribution des sentiments:")
    print(df['sentiment'].value_counts())
    
    # Initialiser le préprocesseur
    preprocessor = TweetPreprocessor()
    
    # Prétraiter les tweets
    print("\n🔄 Prétraitement des tweets...")
    df['cleaned_text'] = df['text'].apply(preprocessor.preprocess_to_string)
    df['tokens'] = df['text'].apply(preprocessor.preprocess)
    
    # Supprimer les tweets vides après prétraitement
    df = df[df['cleaned_text'].str.len() > 0]
    df = df[df['tokens'].apply(len) > 0]
    
    print(f"✅ Prétraitement terminé - {len(df)} tweets conservés")
    
    return df


if __name__ == "__main__":
    # Test du prétraitement
    df = load_and_preprocess_data('Tweets.csv', sample_size=1000)
    
    print("\n🔍 Exemples de tweets prétraités:")
    for i in range(5):
        print(f"\n--- Tweet {i+1} ---")
        print(f"Original: {df.iloc[i]['text']}")
        print(f"Nettoyé: {df.iloc[i]['cleaned_text']}")
        print(f"Tokens: {df.iloc[i]['tokens']}")
        print(f"Sentiment: {df.iloc[i]['sentiment']}")
