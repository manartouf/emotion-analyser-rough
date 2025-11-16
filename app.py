# app.py
from flask import Flask, render_template, request
from types import SimpleNamespace
from main import checker  # import the checker function from your main.py

app = Flask(__name__)


def _to_namespace_list(list_of_dicts):
    """
    Convert list of dicts like [{'text': '...'}, ...] to list of objects
    so template can use pTweet.text without changing the HTML.
    """
    return [SimpleNamespace(**d) if isinstance(d, dict) else d for d in list_of_dicts]


def _safe_int(val, default=0, minimum=None, maximum=None):
    try:
        n = int(val)
    except Exception:
        return default
    if minimum is not None and n < minimum:
        return minimum
    if maximum is not None and n > maximum:
        return maximum
    return n


def _safe_float(val, default=0.0, minimum=None, maximum=None):
    try:
        f = float(val)
    except Exception:
        return default
    if minimum is not None and f < minimum:
        return minimum
    if maximum is not None and f > maximum:
        return maximum
    return f


@app.route("/", methods=["GET", "POST"])
def home():
    context = {
        "query": "",
        "max_tweets": 100,
        "min_faves": 0,
        "min_retweets": 0,
        "min_replies": 0,
        "lang": "en",
        "filter_replies": True,
        "polarity": 0.5,
        "subjectivity": 0.5,
        "use_live": False,  # ⚡ Use offline dataset by default
        "csv_path": "sentiment140/training.1600000.processed.noemoticon.csv",
        "use_dataset_label": True,
        "random_state": 42,
    }

    resultModel = {
        "positivePerc": 0,
        "negativePerc": 0,
        "neutralPerc": 0,
        "positiveTweets": [],
        "negativeTweets": [],
        "neutralTweets": [],
    }

    if request.method == "POST":
        # Get user input from the form (validated / normalized)
        context["query"] = request.form.get("query", "").strip()
        context["max_tweets"] = _safe_int(request.form.get("max_tweets"), default=100, minimum=1, maximum=5000)
        context["min_faves"] = _safe_int(request.form.get("min_faves"), default=0, minimum=0)
        context["min_retweets"] = _safe_int(request.form.get("min_retweets"), default=0, minimum=0)
        context["min_replies"] = _safe_int(request.form.get("min_replies"), default=0, minimum=0)
        context["lang"] = request.form.get("lang", "en")
        context["filter_replies"] = request.form.get("filter_replies") == "on"
        context["polarity"] = _safe_float(request.form.get("polarity"), default=0.5, minimum=0.0, maximum=1.0)
        context["subjectivity"] = _safe_float(request.form.get("subjectivity"), default=0.5, minimum=0.0, maximum=1.0)

        # Keep these project options — user can change later if needed
        context["use_live"] = False  # keep offline by default; toggle if you add proxies
        context["csv_path"] = request.form.get("csv_path", context["csv_path"])
        context["use_dataset_label"] = request.form.get("use_dataset_label", "True") in ("True", "true", "1", "on")

        # Ensure query isn't empty before running (checker can handle empty but better UX)
        if context["query"] == "":
            # run checker with query empty (it will use unfiltered sample) OR skip - here we call it
            pass

        # Call the main sentiment analysis function
        raw_result = checker(context)

        # Round percentages for nicer display and guard against None
        def _r(v):
            try:
                return round(float(v), 2)
            except Exception:
                return 0.0

        resultModel = {
            "positivePerc": _r(raw_result.get("positivePerc", 0)),
            "negativePerc": _r(raw_result.get("negativePerc", 0)),
            "neutralPerc": _r(raw_result.get("neutralPerc", 0)),
            # convert tweet dicts to objects so home.html can use pTweet.text unchanged
            "positiveTweets": _to_namespace_list(raw_result.get("positiveTweets", [])),
            "negativeTweets": _to_namespace_list(raw_result.get("negativeTweets", [])),
            "neutralTweets": _to_namespace_list(raw_result.get("neutralTweets", [])),
        }

    # Set displayed context.query to at least something readable
    if not context["query"]:
        context["query"] = ""

    return render_template("home.html", context=context, resultModel=resultModel)


if __name__ == "__main__":
    # Run on 127.0.0.1:5000 by default
    app.run(debug=True)
