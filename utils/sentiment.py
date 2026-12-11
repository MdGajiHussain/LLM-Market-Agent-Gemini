from textblob import TextBlob

def score_sentiment(text: str) -> str:
    polarity = TextBlob(text or "").sentiment.polarity
    if polarity > 0.10:
        return "Positive"
    if polarity < -0.10:
        return "Negative"
    return "Neutral"
