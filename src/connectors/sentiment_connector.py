import tweepy
import os
import pandas as pd
from nltk.sentiment.vader import SentimentIntensityAnalyzer
from dotenv import load_dotenv
import datetime

# Cargar NLTK VADER lexicon si no está descargado
try:
    SentimentIntensityAnalyzer()
except LookupError:
    import nltk
    nltk.download('vader_lexicon')

def get_tweets_sentiment(query: str, start_date: datetime.datetime, end_date: datetime.datetime, limit: int = 100) -> pd.DataFrame:
    """
    Extrae tweets relacionados con una consulta y calcula su sentimiento utilizando NLTK VADER.

    Args:
        query (str): La palabra clave o frase a buscar en Twitter.
        start_date (datetime.datetime): Fecha de inicio para la búsqueda de tweets.
        end_date (datetime.datetime): Fecha de fin para la búsqueda de tweets.
        limit (int): Número máximo de tweets a extraer.

    Returns:
        pd.DataFrame: DataFrame con tweets, timestamps y scores de sentimiento.
                      Retorna un DataFrame vacío si no se pueden extraer tweets o si las credenciales no son válidas.
    """
    load_dotenv()
    consumer_key = os.getenv("TWITTER_CONSUMER_KEY")
    consumer_secret = os.getenv("TWITTER_CONSUMER_SECRET")
    access_token = os.getenv("TWITTER_ACCESS_TOKEN")
    access_token_secret = os.getenv("TWITTER_ACCESS_TOKEN_SECRET")

    if not all([consumer_key, consumer_secret, access_token, access_token_secret]):
        print("[ERROR] Las credenciales de la API de Twitter no están configuradas en el archivo .env.")
        print("Por favor, añade TWITTER_CONSUMER_KEY, TWITTER_CONSUMER_SECRET, TWITTER_ACCESS_TOKEN, TWITTER_ACCESS_TOKEN_SECRET.")
        return pd.DataFrame()

    try:
        auth = tweepy.OAuthHandler(consumer_key, consumer_secret)
        auth.set_access_token(access_token, access_token_secret)
        api = tweepy.API(auth, wait_on_rate_limit=True)
    except tweepy.TweepyException as e:
        print(f"[ERROR] Error al autenticar con la API de Twitter: {e}")
        return pd.DataFrame()

    analyzer = SentimentIntensityAnalyzer()
    tweets_data = []

    try:
        # Usar search_full_archive o search_recent si se tiene acceso a la API v2
        # Para la API v1.1 (standard), se usa api.search_tweets
        # Nota: la API v1.1 tiene limitaciones en el rango de fechas y el número de tweets históricos.
        # Para un uso más robusto, se recomienda la API v2 (requiere acceso de desarrollador elevado).
        
        # Adaptación para la API v1.1 (standard)
        for tweet in tweepy.Cursor(api.search_tweets,
                                   q=query,
                                   lang="en", # Limitar a inglés para VADER
                                   since_id=None, # No usar since_id para buscar en un rango
                                   until=end_date.strftime('%Y-%m-%d')).items(limit):
            
            # Filtrar por fecha manualmente ya que api.search_tweets no tiene 'start_time'
            tweet_datetime = tweet.created_at
            if start_date <= tweet_datetime <= end_date:
                vs = analyzer.polarity_scores(tweet.text)
                tweets_data.append({
                    'timestamp': tweet_datetime,
                    'text': tweet.text,
                    'compound_sentiment': vs['compound'],
                    'positive_sentiment': vs['pos'],
                    'negative_sentiment': vs['neg'],
                    'neutral_sentiment': vs['neu']
                })
    except tweepy.TweepyException as e:
        print(f"[ERROR] Error al extraer tweets: {e}")
        return pd.DataFrame()

    return pd.DataFrame(tweets_data)

if __name__ == '__main__':
    print("Ejecutando prueba del conector de sentimiento...")
    # Asegúrate de tener tus credenciales de Twitter en un archivo .env
    # TWITTER_CONSUMER_KEY="..."
    # TWITTER_CONSUMER_SECRET="..."
    # TWITTER_ACCESS_TOKEN="..."
    # TWITTER_ACCESS_TOKEN_SECRET="..."

    test_query = "Compound Governance"
    test_start_date = datetime.datetime(2023, 1, 1)
    test_end_date = datetime.datetime(2023, 1, 31)
    test_limit = 50

    sentiment_df = get_tweets_sentiment(test_query, test_start_date, test_end_date, test_limit)

    if not sentiment_df.empty:
        print(f"Se extrajeron {len(sentiment_df)} tweets con sentimiento:")
        print(sentiment_df.head())
        print("\nSentimiento promedio (compound):", sentiment_df['compound_sentiment'].mean())
    else:
        print("No se pudieron extraer tweets o hubo un error.")
