<div align="center">

<img src="docs/images/banner.webp" alt="Tweet Sentiment Analyzer sorts English tweets into positive, neutral or negative, with Spark and Flask" width="100%">

![Apache Spark](https://img.shields.io/badge/Spark_MLlib-101326?logo=apachespark&logoColor=e25a1c)
![Python](https://img.shields.io/badge/Python_3.11-101326?logo=python&logoColor=4f8fcf)
![scikit-learn](https://img.shields.io/badge/scikit--learn-101326?logo=scikitlearn&logoColor=f7931e)
![Flask](https://img.shields.io/badge/Flask-101326?logo=flask&logoColor=white)
![Jupyter](https://img.shields.io/badge/Jupyter-101326?logo=jupyter&logoColor=f37626)
![Docker](https://img.shields.io/badge/Docker-101326?logo=docker&logoColor=2496ed)

**[See it on my portfolio →](https://adem-massous.dev/#twitter)**

</div>

## Why this project

Social networks produce far too many messages to read one by one. This project tells automatically whether an English tweet is positive, neutral or negative.

It has two parts:

- **An analysis with Spark**: three notebooks clean 27,000 tweets, train two models and compare them.
- **A web app**: type a tweet and get its sentiment, from a second kind of model served by a Flask API.

## What it does

<table>
<tr>
<td width="50%"><img src="docs/images/app.webp" alt="A tweet classified as positive with 93% confidence"><br><b>Reads a tweet.</b> The app gives the sentiment, its confidence and the probability of each class. The interface is in French, the tweets in English.</td>
<td width="50%"><img src="docs/images/word-clouds.webp" alt="Word clouds of positive, negative and neutral tweets"><br><b>Shows the vocabulary.</b> One word cloud per sentiment, from the Spark notebooks.</td>
</tr>
<tr>
<td><img src="docs/images/dataset.webp" alt="Number of tweets per sentiment and three examples to try"><br><b>Describes the data.</b> The number of tweets per class, and examples to try in one click.</td>
<td><img src="docs/images/top-words.webp" alt="The 15 most frequent words for each sentiment"><br><b>Compares the words.</b> Some words are frequent in every class, which is part of what makes the task hard.</td>
</tr>
</table>

## How it works

```mermaid
flowchart LR
    CSV[("27,481 tweets")] --> CLEAN["Cleaning<br/>and tokens"]
    CLEAN --> TF["TF-IDF<br/>Spark"]
    TF --> LOGREG["Logistic regression"]
    TF --> NB["Naive Bayes"]
    CSV --> W2V["Word2Vec<br/>gensim"]
    W2V --> RF["Random Forest<br/>scikit-learn"]
    RF --> API["API<br/>Flask"]
    API <--> UI["Web page"]
```

1. **Clean.** Links, mentions, hashtags, numbers and punctuation are removed, then the very common words.
2. **Turn text into numbers.** Spark uses TF-IDF. The web app averages the Word2Vec vectors of the words.
3. **Train.** Each model learns from 80% of the tweets.
4. **Test.** The other 20% measure how often it's right.

## Results

| Model | Features | Correct answers |
|---|---|---|
| Random Forest (web app) | Word2Vec | **about 62%** |
| Logistic regression, tuned by cross-validation | TF-IDF, Spark | **60.4%** |
| Logistic regression | TF-IDF, Spark | 58.3% |
| Naive Bayes | TF-IDF, Spark | 55.2% |
| Always answering "neutral" | none | 40 to 42% |

The Random Forest and the Spark models were tested on different random splits, so the gap between them is only indicative.

Three classes make the task hard: many tweets sit between neutral and something else. Cleaning also removes words like "not", so "happy" and "not happy" look the same to the models. A pretrained language model such as BERT would be the next thing to try.

## Run it

You need Docker with Compose.

**The web app only**

```bash
git clone https://github.com/TheMassous/Tweet-Sentiment-Analyzer.git
cd Tweet-Sentiment-Analyzer
docker compose up -d --build backend frontend
```

The first start trains the model, which takes about a minute. Then open http://localhost.

**The Spark notebooks**

```bash
docker compose up -d --build jupyter
```

Open http://localhost:8888 and run the notebooks in `work/notebooks` in order: `01_preprocessing`, `02_classification`, `03_visualizations`. This also starts a Spark master and two workers. The notebooks themselves run Spark in local mode, which is enough for this amount of data.

The same steps also exist as scripts:

```bash
docker compose exec jupyter python work/scripts/preprocess_spark.py
docker compose exec jupyter python work/scripts/train_classifier.py
```

Run `docker compose down` to stop everything.

## The API

```bash
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d '{"text": "I love this amazing product!"}'
```

| Route | Role |
|---|---|
| `POST /predict` | Sentiment of one tweet |
| `POST /batch-predict` | Sentiment of a list of tweets |
| `GET /stats` | Number of tweets per class |
| `GET /health` | Checks that the model is loaded |

## Inside the repository

| Path | Role |
|---|---|
| `spark-notebooks` | Preprocessing, classification and charts with Spark |
| `spark-scripts` | The same steps as Python scripts |
| `preprocess.py`, `train_model.py` | Cleaning and training of the web app's model |
| `app.py` | Flask API |
| `frontend` | Web page: HTML, CSS and JavaScript |
| `data` | Tweets, prepared data and the best Spark model |

## Credits

The tweets come from Kaggle's [Tweet Sentiment Extraction](https://www.kaggle.com/competitions/tweet-sentiment-extraction) dataset.

## Author

**Adem Massous**, engineering student in AI, data and computer science at EILCO.
[Portfolio](https://adem-massous.dev) · [LinkedIn](https://www.linkedin.com/in/ademmassous/) · [GitHub](https://github.com/TheMassous)
