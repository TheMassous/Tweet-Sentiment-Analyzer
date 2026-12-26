"""
Script PySpark pour le prétraitement des tweets
Projet 3 - Analyse de sentiments sur des tweets (Big Data)
"""

from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col, lower, regexp_replace, trim, length, 
    udf, array, split, explode, count, desc
)
from pyspark.sql.types import StringType, ArrayType
from pyspark.ml.feature import Tokenizer, StopWordsRemover, HashingTF, IDF
import re


class SparkTweetPreprocessor:
    """
    Classe pour le prétraitement de tweets avec PySpark
    """
    
    def __init__(self, app_name="TweetSentimentAnalysis"):
        """
        Initialiser SparkSession
        """
        self.spark = SparkSession.builder \
            .appName(app_name) \
            .config("spark.driver.memory", "4g") \
            .config("spark.executor.memory", "4g") \
            .getOrCreate()
        
        # Configuration du niveau de log
        self.spark.sparkContext.setLogLevel("WARN")
        
        print("✅ SparkSession créée avec succès")
        print(f"   Version Spark: {self.spark.version}")
        print(f"   Master: {self.spark.sparkContext.master}")
    
    def load_data(self, csv_path):
        """
        Charger le dataset de tweets
        """
        print(f"\n📂 Chargement des données depuis: {csv_path}")
        
        df = self.spark.read.csv(
            csv_path,
            header=True,
            inferSchema=True,
            encoding='utf-8'
        )
        # Ignorer les lignes sans sentiment
        df = df.dropna(subset=["sentiment"])
        
        print(f"✅ {df.count()} tweets chargés")
        print(f"   Colonnes: {df.columns}")
        
        # Afficher la distribution des classes
        print("\n📊 Distribution des sentiments:")
        df.groupBy("sentiment").count().orderBy(desc("count")).show()
        
        return df
    
    def clean_text(self, df, text_column="text"):
        """
        Nettoyer le texte des tweets
        """
        print("\n🧹 Nettoyage du texte...")
        
        # 1. Convertir en minuscules
        df = df.withColumn("text_clean", lower(col(text_column)))
        
        # 2. Supprimer les URLs
        df = df.withColumn(
            "text_clean",
            regexp_replace(col("text_clean"), r'http\S+|www\S+|https\S+', '')
        )
        
        # 3. Supprimer les mentions (@user)
        df = df.withColumn(
            "text_clean",
            regexp_replace(col("text_clean"), r'@\w+', '')
        )
        
        # 4. Supprimer les hashtags (#tag)
        df = df.withColumn(
            "text_clean",
            regexp_replace(col("text_clean"), r'#\w+', '')
        )
        
        # 5. Supprimer les chiffres
        df = df.withColumn(
            "text_clean",
            regexp_replace(col("text_clean"), r'\d+', '')
        )
        
        # 6. Supprimer la ponctuation
        df = df.withColumn(
            "text_clean",
            regexp_replace(col("text_clean"), r'[^\w\s]', '')
        )
        
        # 7. Supprimer les espaces multiples
        df = df.withColumn(
            "text_clean",
            regexp_replace(col("text_clean"), r'\s+', ' ')
        )
        
        # 8. Trim
        df = df.withColumn("text_clean", trim(col("text_clean")))
        
        # Filtrer les tweets vides
        df = df.filter(length(col("text_clean")) > 0)
        
        print(f"✅ Nettoyage terminé - {df.count()} tweets conservés")
        
        return df
    
    def tokenize(self, df, input_col="text_clean", output_col="tokens"):
        """
        Tokenisation des tweets
        """
        print("\n🔤 Tokenisation...")
        
        tokenizer = Tokenizer(inputCol=input_col, outputCol=output_col)
        df = tokenizer.transform(df)
        
        print("✅ Tokenisation terminée")
        
        return df
    
    def remove_stopwords(self, df, input_col="tokens", output_col="tokens_filtered"):
        """
        Supprimer les stopwords
        """
        print("\n🚫 Suppression des stopwords...")
        
        # StopWords en anglais
        remover = StopWordsRemover(
            inputCol=input_col,
            outputCol=output_col,
            stopWords=StopWordsRemover.loadDefaultStopWords("english")
        )
        
        df = remover.transform(df)
        
        # Filtrer les tweets avec au moins 1 token
        df = df.filter(col(output_col).isNotNull())
        
        print("✅ Stopwords supprimés")
        
        return df
    
    def extract_features(self, df, input_col="tokens_filtered"):
        """
        Extraction de features avec TF-IDF
        """
        print("\n📊 Extraction de features (TF-IDF)...")
        
        # HashingTF
        hashingTF = HashingTF(
            inputCol=input_col,
            outputCol="raw_features",
            numFeatures=10000
        )
        featurized_data = hashingTF.transform(df)
        
        # IDF
        idf = IDF(
            inputCol="raw_features",
            outputCol="features"
        )
        idf_model = idf.fit(featurized_data)
        df = idf_model.transform(featurized_data)
        
        print("✅ Features TF-IDF extraites")
        
        return df, idf_model
    
    def prepare_for_ml(self, df):
        """
        Préparer les données pour le ML
        """
        print("\n🎯 Préparation pour le Machine Learning...")
        
        # Convertir les labels en indices numériques
        from pyspark.ml.feature import StringIndexer
        
        indexer = StringIndexer(
            inputCol="sentiment",
            outputCol="label"
        )
        df = indexer.fit(df).transform(df)
        
        # Sélectionner les colonnes nécessaires
        df = df.select("text", "text_clean", "tokens_filtered", "features", "label", "sentiment")
        
        print("✅ Données prêtes pour le ML")
        print(f"   Nombre d'exemples: {df.count()}")
        
        return df
    
    def get_vocabulary_stats(self, df, tokens_col="tokens_filtered"):
        """
        Obtenir des statistiques sur le vocabulaire
        """
        print("\n📈 Statistiques du vocabulaire...")
        
        # Exploser les tokens
        words_df = df.select(explode(col(tokens_col)).alias("word"))
        
        # Compter les occurrences
        word_counts = words_df.groupBy("word").count().orderBy(desc("count"))
        
        total_words = words_df.count()
        unique_words = word_counts.count()
        
        print(f"   Total de mots: {total_words:,}")
        print(f"   Vocabulaire unique: {unique_words:,}")
        print("\n   Top 20 mots les plus fréquents:")
        word_counts.show(20, truncate=False)
        
        return word_counts
    
    def save_preprocessed_data(self, df, output_path):
        """
        Sauvegarder les données prétraitées
        """
        print(f"\n💾 Sauvegarde des données prétraitées...")
        
        df.write.mode("overwrite").parquet(output_path)
        
        print(f"✅ Données sauvegardées dans: {output_path}")
    
    def full_pipeline(self, csv_path, output_path=None):
        """
        Pipeline complet de prétraitement
        """
        print("\n" + "="*80)
        print("🚀 PIPELINE DE PRÉTRAITEMENT PYSPARK")
        print("="*80)
        
        # 1. Charger les données
        df = self.load_data(csv_path)
        
        # 2. Nettoyer le texte
        df = self.clean_text(df)
        
        # 3. Tokeniser
        df = self.tokenize(df)
        
        # 4. Supprimer les stopwords
        df = self.remove_stopwords(df)
        
        # 5. Extraire les features
        df, idf_model = self.extract_features(df)
        
        # 6. Préparer pour le ML
        df = self.prepare_for_ml(df)
        
        # 7. Statistiques du vocabulaire
        vocab_stats = self.get_vocabulary_stats(df)
        
        # 8. Sauvegarder (optionnel)
        if output_path:
            self.save_preprocessed_data(df, output_path)
        
        print("\n" + "="*80)
        print("✅ PRÉTRAITEMENT TERMINÉ AVEC SUCCÈS!")
        print("="*80)
        
        return df, vocab_stats
    
    def stop(self):
        """
        Arrêter SparkSession
        """
        self.spark.stop()
        print("\n✅ SparkSession arrêtée")


# Fonction principale
def main():
    """
    Fonction principale pour exécuter le preprocessing
    """
    # Créer le preprocessor
    preprocessor = SparkTweetPreprocessor(app_name="TweetSentimentPreprocessing")
    
    # Chemin des données
    csv_path = "/opt/spark-data/Tweets.csv"
    output_path = "/opt/spark-data/preprocessed_tweets.parquet"
    
    try:
        # Exécuter le pipeline
        df, vocab_stats = preprocessor.full_pipeline(csv_path, output_path)
        
        # Afficher quelques exemples
        print("\n📝 Exemples de tweets prétraités:")
        df.select("text", "text_clean", "tokens_filtered", "sentiment").show(5, truncate=50)
        
    finally:
        # Arrêter Spark
        preprocessor.stop()


if __name__ == "__main__":
    main()
