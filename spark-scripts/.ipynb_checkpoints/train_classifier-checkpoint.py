"""
Script PySpark pour la classification des tweets avec MLlib
Projet 3 - Analyse de sentiments sur des tweets (Big Data)
"""

from pyspark.sql import SparkSession
from pyspark.ml import Pipeline
from pyspark.ml.feature import StringIndexer, IndexToString
from pyspark.ml.classification import LogisticRegression, NaiveBayes
from pyspark.ml.evaluation import MulticlassClassificationEvaluator
from pyspark.ml.tuning import CrossValidator, ParamGridBuilder
from pyspark.sql.functions import col
import time


class SparkTweetClassifier:
    """
    Classe pour la classification de tweets avec Spark MLlib
    """
    
    def __init__(self, app_name="TweetSentimentClassification"):
        """
        Initialiser SparkSession
        """
        self.spark = SparkSession.builder \
            .appName(app_name) \
            .config("spark.driver.memory", "4g") \
            .config("spark.executor.memory", "4g") \
            .getOrCreate()
        
        self.spark.sparkContext.setLogLevel("WARN")
        
        print("✅ SparkSession créée avec succès")
        print(f"   Version Spark: {self.spark.version}")
    
    def load_preprocessed_data(self, parquet_path):
        """
        Charger les données prétraitées
        """
        print(f"\n📂 Chargement des données depuis: {parquet_path}")
        
        df = self.spark.read.parquet(parquet_path)
        
        print(f"✅ {df.count()} tweets chargés")
        print(f"   Colonnes: {df.columns}")
        
        return df
    
    def split_data(self, df, train_ratio=0.8, seed=42):
        """
        Diviser les données en train/test
        """
        print(f"\n✂️ Division des données ({int(train_ratio*100)}% train / {int((1-train_ratio)*100)}% test)...")
        
        train_data, test_data = df.randomSplit([train_ratio, 1-train_ratio], seed=seed)
        
        print(f"✅ Train: {train_data.count()} exemples")
        print(f"✅ Test: {test_data.count()} exemples")
        
        # Distribution des classes
        print("\n📊 Distribution train:")
        train_data.groupBy("sentiment").count().show()
        
        print("📊 Distribution test:")
        test_data.groupBy("sentiment").count().show()
        
        return train_data, test_data
    
    def train_logistic_regression(self, train_data, test_data):
        """
        Entraîner un modèle de Régression Logistique
        """
        print("\n" + "="*80)
        print("🚀 ENTRAÎNEMENT - LOGISTIC REGRESSION")
        print("="*80)
        
        start_time = time.time()
        
        # Créer le modèle
        lr = LogisticRegression(
            featuresCol="features",
            labelCol="label",
            maxIter=100,
            regParam=0.01,
            elasticNetParam=0.0
        )
        
        # Entraîner
        print("\n⏳ Entraînement en cours...")
        lr_model = lr.fit(train_data)
        
        training_time = time.time() - start_time
        print(f"✅ Entraînement terminé en {training_time:.2f} secondes")
        
        # Prédictions
        print("\n🔮 Prédictions sur le test set...")
        predictions = lr_model.transform(test_data)
        
        # Évaluation
        self.evaluate_model(predictions, "Logistic Regression")
        
        return lr_model, predictions
    
    def train_naive_bayes(self, train_data, test_data):
        """
        Entraîner un modèle Naive Bayes
        """
        print("\n" + "="*80)
        print("🚀 ENTRAÎNEMENT - NAIVE BAYES")
        print("="*80)
        
        start_time = time.time()
        
        # Créer le modèle
        nb = NaiveBayes(
            featuresCol="features",
            labelCol="label",
            smoothing=1.0,
            modelType="multinomial"
        )
        
        # Entraîner
        print("\n⏳ Entraînement en cours...")
        nb_model = nb.fit(train_data)
        
        training_time = time.time() - start_time
        print(f"✅ Entraînement terminé en {training_time:.2f} secondes")
        
        # Prédictions
        print("\n🔮 Prédictions sur le test set...")
        predictions = nb_model.transform(test_data)
        
        # Évaluation
        self.evaluate_model(predictions, "Naive Bayes")
        
        return nb_model, predictions
    
    def evaluate_model(self, predictions, model_name):
        """
        Évaluer les performances du modèle
        """
        print(f"\n📊 ÉVALUATION - {model_name}")
        print("-" * 80)
        
        # Accuracy
        accuracy_evaluator = MulticlassClassificationEvaluator(
            labelCol="label",
            predictionCol="prediction",
            metricName="accuracy"
        )
        accuracy = accuracy_evaluator.evaluate(predictions)
        
        # F1 Score
        f1_evaluator = MulticlassClassificationEvaluator(
            labelCol="label",
            predictionCol="prediction",
            metricName="f1"
        )
        f1 = f1_evaluator.evaluate(predictions)
        
        # Precision
        precision_evaluator = MulticlassClassificationEvaluator(
            labelCol="label",
            predictionCol="prediction",
            metricName="weightedPrecision"
        )
        precision = precision_evaluator.evaluate(predictions)
        
        # Recall
        recall_evaluator = MulticlassClassificationEvaluator(
            labelCol="label",
            predictionCol="prediction",
            metricName="weightedRecall"
        )
        recall = recall_evaluator.evaluate(predictions)
        
        print(f"   🎯 Accuracy:  {accuracy:.4f} ({accuracy*100:.2f}%)")
        print(f"   📈 F1 Score:  {f1:.4f}")
        print(f"   🔍 Precision: {precision:.4f}")
        print(f"   🔄 Recall:    {recall:.4f}")
        
        # Matrice de confusion
        print("\n📋 Matrice de confusion:")
        predictions.groupBy("label", "prediction").count().show()
        
        # Exemples de prédictions
        print("\n📝 Exemples de prédictions:")
        predictions.select("text", "sentiment", "prediction").show(10, truncate=50)
        
        return {
            "accuracy": accuracy,
            "f1": f1,
            "precision": precision,
            "recall": recall
        }
    
    def train_with_cross_validation(self, train_data, test_data, model_type="lr"):
        """
        Entraîner avec Cross-Validation pour optimiser les hyperparamètres
        """
        print("\n" + "="*80)
        print(f"🚀 ENTRAÎNEMENT AVEC CROSS-VALIDATION - {model_type.upper()}")
        print("="*80)
        
        start_time = time.time()
        
        # Choisir le modèle
        if model_type == "lr":
            estimator = LogisticRegression(
                featuresCol="features",
                labelCol="label"
            )
            param_grid = ParamGridBuilder() \
                .addGrid(estimator.regParam, [0.01, 0.1]) \
                .addGrid(estimator.maxIter, [50, 100]) \
                .build()
        else:  # naive bayes
            estimator = NaiveBayes(
                featuresCol="features",
                labelCol="label"
            )
            param_grid = ParamGridBuilder() \
                .addGrid(estimator.smoothing, [0.5, 1.0, 1.5]) \
                .build()
        
        # Cross-validator
        evaluator = MulticlassClassificationEvaluator(
            labelCol="label",
            predictionCol="prediction",
            metricName="accuracy"
        )
        
        cv = CrossValidator(
            estimator=estimator,
            estimatorParamMaps=param_grid,
            evaluator=evaluator,
            numFolds=3,
            seed=42
        )
        
        # Entraîner
        print("\n⏳ Cross-validation en cours...")
        cv_model = cv.fit(train_data)
        
        training_time = time.time() - start_time
        print(f"✅ Cross-validation terminée en {training_time:.2f} secondes")
        
        # Meilleur modèle
        best_model = cv_model.bestModel
        print(f"\n🏆 Meilleurs hyperparamètres:")
        print(f"   {best_model.explainParams()}")
        
        # Prédictions
        print("\n🔮 Prédictions sur le test set...")
        predictions = cv_model.transform(test_data)
        
        # Évaluation
        metrics = self.evaluate_model(predictions, f"{model_type.upper()} (Cross-Validated)")
        
        return cv_model, predictions, metrics
    
    def compare_models(self, train_data, test_data):
        """
        Comparer les performances des différents modèles
        """
        print("\n" + "="*80)
        print("🏆 COMPARAISON DES MODÈLES")
        print("="*80)
        
        results = {}
        
        # 1. Logistic Regression
        lr_model, lr_predictions = self.train_logistic_regression(train_data, test_data)
        lr_metrics = self.evaluate_model(lr_predictions, "LR")
        results["Logistic Regression"] = lr_metrics
        
        # 2. Naive Bayes
        nb_model, nb_predictions = self.train_naive_bayes(train_data, test_data)
        nb_metrics = self.evaluate_model(nb_predictions, "NB")
        results["Naive Bayes"] = nb_metrics
        
        # Résumé
        print("\n" + "="*80)
        print("📊 RÉSUMÉ DES PERFORMANCES")
        print("="*80)
        
        for model_name, metrics in results.items():
            print(f"\n{model_name}:")
            print(f"   Accuracy:  {metrics['accuracy']:.4f}")
            print(f"   F1 Score:  {metrics['f1']:.4f}")
            print(f"   Precision: {metrics['precision']:.4f}")
            print(f"   Recall:    {metrics['recall']:.4f}")
        
        # Meilleur modèle
        best_model_name = max(results, key=lambda k: results[k]['accuracy'])
        print(f"\n🏆 Meilleur modèle: {best_model_name}")
        print(f"   Accuracy: {results[best_model_name]['accuracy']:.4f}")
        
        return results
    
    def save_model(self, model, model_path):
        """
        Sauvegarder le modèle
        """
        print(f"\n💾 Sauvegarde du modèle dans: {model_path}")
        model.write().overwrite().save(model_path)
        print("✅ Modèle sauvegardé")
    
    def stop(self):
        """
        Arrêter SparkSession
        """
        self.spark.stop()
        print("\n✅ SparkSession arrêtée")


# Fonction principale
def main():
    """
    Fonction principale pour exécuter la classification
    """
    # Créer le classifier
    classifier = SparkTweetClassifier(app_name="TweetSentimentClassification")
    
    # Chemin des données
    data_path = "/opt/spark-data/preprocessed_tweets.parquet"
    
    try:
        # 1. Charger les données
        df = classifier.load_preprocessed_data(data_path)
        
        # 2. Diviser les données
        train_data, test_data = classifier.split_data(df, train_ratio=0.8)
        
        # 3. Comparer les modèles
        results = classifier.compare_models(train_data, test_data)
        
        # 4. Entraîner avec cross-validation (optionnel)
        print("\n\n" + "="*80)
        print("🎯 ENTRAÎNEMENT AVEC CROSS-VALIDATION (OPTIONNEL)")
        print("="*80)
        
        # Logistic Regression avec CV
        lr_cv_model, lr_cv_pred, lr_cv_metrics = classifier.train_with_cross_validation(
            train_data, test_data, model_type="lr"
        )
        
        # 5. Sauvegarder le meilleur modèle
        classifier.save_model(lr_cv_model, "/opt/spark-data/models/best_model")
        
    finally:
        # Arrêter Spark
        classifier.stop()


if __name__ == "__main__":
    main()
