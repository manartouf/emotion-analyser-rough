# main.py
import pandas as pd
from textblob import TextBlob
import re


def checker(context):
    query = context["query"].lower()
    df = pd.read_csv(context["csv_path"], encoding="latin-1", header=None)
    df.columns = ["target", "ids", "date", "flag", "user", "text"]

    # Filter only tweets that actually contain the keyword (case-insensitive)
    filtered = df[df["text"].str.contains(rf"\b{re.escape(query)}\b", case=False, na=False)].copy()

    if filtered.empty:
        return {
            "positivePerc": 0,
            "negativePerc": 0,
            "neutralPerc": 0,
            "positiveTweets": ["No relevant tweets found."],
            "negativeTweets": [],
            "neutralTweets": [],
        }

    # Limit sample for performance
    sample = filtered.sample(min(context["max_tweets"], len(filtered)), random_state=42)

    pos, neg, neu = [], [], []

    for _, row in sample.iterrows():
        tweet = row["text"].strip()

        # If keyword appears in a link or mention, mark as neutral
        if re.search(r"http\S*"+re.escape(query)+r"\S*", tweet, re.IGNORECASE) or re.search(r"@\S*"+re.escape(query)+r"\S*", tweet, re.IGNORECASE):
            neu.append(tweet)
            continue

        # Sentiment analysis
        score = TextBlob(tweet).sentiment.polarity
        if score > 0.05:
            pos.append(tweet)
        elif score < -0.05:
            neg.append(tweet)
        else:
            neu.append(tweet)

    # Remove duplicates or blank entries
    pos = [t for t in pos if t.strip()]
    neg = [t for t in neg if t.strip()]
    neu = [t for t in neu if t.strip()]

    total = len(pos) + len(neg) + len(neu)
    if total == 0:
        total = 1  # avoid division by zero

    result = {
        "positivePerc": round(len(pos) / total * 100, 1),
        "negativePerc": round(len(neg) / total * 100, 1),
        "neutralPerc": round(len(neu) / total * 100, 1),
        "positiveTweets": pos[:10],
        "negativeTweets": neg[:10],
        "neutralTweets": neu[:10],
    }

    return result
