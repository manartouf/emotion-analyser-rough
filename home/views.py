from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from main import checker
# import snscrape.modules.twitter as sntwitter
from textblob import TextBlob
#import subprocess

# Create your views here.
def index(request):
    query = ""
    lang = "en"
    min_retweets = 0
    min_faves = 0
    min_replies = 0
    max_tweets = 100
    filter_replies = False
    
    context = {
        'query': query.capitalize(),
        'lang': lang,
        'min_retweets': min_retweets,
        'min_faves': min_faves,
        'min_replies': min_replies,
        'max_tweets': max_tweets,
        'filter_replies': filter_replies,
        'polarity': 0,
        'subjectivity': 0.5,
    }
    resultModel = {
        'positivePerc': 0.0,
        'negativePerc': 0.0,
        'neutralPerc': 0.0,
        'positiveTweets': [],
        'negativeTweets': [],
        'neutralTweets': [],
    }
    if request.method == 'POST':
        tweets = fetch_tweets(context['query'], context['max_tweets'])
        resultModel = analyze_sentiment(tweets)
        context['query'] = request.POST.get('query').capitalize() if request.POST.get('query') else " "
        context['lang'] = request.POST.get('lang') if request.POST.get('lang') else "en"
        context['min_retweets'] = int(request.POST.get('min_retweets')) if request.POST.get('min_retweets') and int(request.POST.get('min_retweets')) > 0 else 0
        context['min_faves'] = int(request.POST.get('min_faves')) if request.POST.get('min_faves') and int(request.POST.get('min_faves')) > 0 else 0
        context['min_replies'] = int(request.POST.get('min_replies')) if request.POST.get('min_replies') and int(request.POST.get('min_replies')) > 0 else 0

        context['max_tweets'] = int(request.POST.get('max_tweets')) if request.POST.get('max_tweets') and int(request.POST.get('max_tweets')) > 1 else 1
        if context['max_tweets'] > 5000:
            context['max_tweets'] = 5000

        context['polarity'] = float(request.POST.get('polarity')) if request.POST.get('polarity') else 0
        if context['polarity'] > 1:
            context['polarity'] = 1
        elif context['polarity'] < 0:
            context['polarity'] = 0

        context['subjectivity'] = float(request.POST.get('subjectivity')) if request.POST.get('subjectivity') else 0
        if context['subjectivity'] > 1:
            context['subjectivity'] = 1
        elif context['subjectivity'] < 0:
            context['subjectivity'] = 0

        if request.POST.get('filter_replies') == 'on':
            context['filter_replies'] = True
        
        print("Context:", context)
        
        resultModel = checker(context)

    print("resultModel:", resultModel)
    return render(request, 'home.html', {'context': context, 'resultModel': resultModel})


# === Updated function to fetch tweets via snscrape CLI with proper parsing ===
import snscrape.modules.twitter as sntwitter

def fetch_tweets(query, max_tweets=100):
    tweets_list = []
    for i, tweet in enumerate(sntwitter.TwitterSearchScraper(f'{query} lang:en').get_items()):
        if i >= max_tweets:
            break
        tweets_list.append(tweet.content)  # Only tweet text
    return tweets_list



def analyze_sentiment(tweets):
    positive, negative, neutral = 0, 0, 0
    positive_tweets, negative_tweets, neutral_tweets = [], [], []

    for tweet in tweets:
        analysis = TextBlob(tweet)
        polarity = analysis.sentiment.polarity

        if polarity > 0:
            positive += 1
            positive_tweets.append(tweet)
        elif polarity < 0:
            negative += 1
            negative_tweets.append(tweet)
        else:
            neutral += 1
            neutral_tweets.append(tweet)

    total = len(tweets)
    if total == 0:
        return {
            'positivePerc': 0,
            'negativePerc': 0,
            'neutralPerc': 0,
            'positiveTweets': [],
            'negativeTweets': [],
            'neutralTweets': []
        }

    return {
        'positivePerc': round((positive / total) * 100, 2),
        'negativePerc': round((negative / total) * 100, 2),
        'neutralPerc': round((neutral / total) * 100, 2),
        'positiveTweets': positive_tweets,
        'negativeTweets': negative_tweets,
        'neutralTweets': neutral_tweets
    }
