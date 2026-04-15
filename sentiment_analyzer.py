from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
import praw
from config import REDDIT_CLIENT_ID, REDDIT_SECRET

analyzer = SentimentIntensityAnalyzer()


def get_reddit_sentiment(ticker, limit=50):
    """
    Fetch recent Reddit posts about a stock ticker
    Returns: average sentiment score (-1 to +1)
    """
    reddit = praw.Reddit(
        client_id=REDDIT_CLIENT_ID,
        client_secret=REDDIT_SECRET,
        user_agent="TradingBot/1.0"
    )

    subreddit = reddit.subreddit("wallstreetbets")
    posts = subreddit.search(ticker, limit=limit, time_filter="day")

    scores = []
    for post in posts:
        sentiment = analyzer.polarity_scores(post.title + " " + (post.selftext[:500]))
        scores.append(sentiment['compound'])

    return sum(scores) / len(scores) if scores else 0


# Quick test without API (use mock data)
def mock_sentiment():
    """For testing without Reddit API key"""
    import random
    return random.uniform(-0.5, 0.5)


if __name__ == "__main__":
    print(f"Mock sentiment: {mock_sentiment():.2f}")