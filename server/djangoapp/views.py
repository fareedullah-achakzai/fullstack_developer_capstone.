
import json
from django.http import JsonResponse, HttpResponse
from django.utils.html import format_html, format_html_join
from django.contrib.auth import authenticate, login, logout
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import get_object_or_404
from .models import Dealer, CarMake, Review


@csrf_exempt
def login_user(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            username = data.get("userName")
            password = data.get("password")

            user = authenticate(request, username=username, password=password)

            if user is not None:
                login(request, user)
                return JsonResponse({
                    "userName": user.username,
                    "status": "Authenticated"
                })

            return JsonResponse({
                "userName": "",
                "status": "Invalid credentials"
            }, status=401)

        except (json.JSONDecodeError, TypeError):
            return JsonResponse({"error": "Invalid JSON"}, status=400)

    return JsonResponse({"error": "POST method required"}, status=405)


def logout_user(request):
    if request.method == "GET":
        logout(request)
        return JsonResponse({"userName": ""})

    return JsonResponse({"error": "GET method required"}, status=405)


def get_dealer_reviews(request, dealer_id):
    dealer = get_object_or_404(Dealer, id=dealer_id)
    reviews = dealer.reviews.all()
    data = []

    for review in reviews:
        data.append({
            "id": review.id,
            "name": review.name,
            "review": review.review,
            "purchase": review.purchase,
            "purchase_date": review.purchase_date
        })

    return JsonResponse(data, safe=False)


def get_all_dealers(request):
    dealers = Dealer.objects.all()
    data = []

    for dealer in dealers:
        data.append({
            "id": dealer.id,
            "name": dealer.name,
            "city": dealer.city,
            "state": dealer.state
        })

    return JsonResponse(data, safe=False)


def get_dealer_by_id(request, dealer_id):
    dealer = get_object_or_404(Dealer, id=dealer_id)

    data = {
        "id": dealer.id,
        "name": dealer.name,
        "city": dealer.city,
        "state": dealer.state
    }

    return JsonResponse(data)


def get_dealers_by_state(request, state):
    dealers = Dealer.objects.filter(state__iexact=state)
    data = []

    for dealer in dealers:
        data.append({
            "id": dealer.id,
            "name": dealer.name,
            "city": dealer.city,
            "state": dealer.state
        })

    return JsonResponse(data, safe=False)


def get_all_car_makes(request):
    car_makes = CarMake.objects.all()
    data = []

    for car_make in car_makes:
        models = []

        for car_model in car_make.models.all():
            models.append({
                "id": car_model.id,
                "name": car_model.name
            })

        data.append({
            "id": car_make.id,
            "name": car_make.make,
            "models": models
        })

    return JsonResponse(data, safe=False)


@csrf_exempt
def analyze_review(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            review_text = data.get("review", "")

            if not review_text:
                return JsonResponse(
                    {"error": "Review text is required"},
                    status=400
                )

            positive_words = [
                "good", "great", "fantastic", "excellent",
                "amazing", "wonderful", "happy", "best"
            ]

            negative_words = [
                "bad", "poor", "terrible", "awful",
                "worst", "disappointed", "horrible"
            ]

            words = review_text.lower().split()

            positive_score = sum(
                1 for word in words
                if word.strip(".,!?") in positive_words
            )

            negative_score = sum(
                1 for word in words
                if word.strip(".,!?") in negative_words
            )

            if positive_score > negative_score:
                sentiment = "positive"
            elif negative_score > positive_score:
                sentiment = "negative"
            else:
                sentiment = "neutral"

            return JsonResponse({
                "review": review_text,
                "sentiment": sentiment
            })

        except (json.JSONDecodeError, TypeError):
            return JsonResponse(
                {"error": "Invalid JSON"},
                status=400
            )

    return JsonResponse(
        {"error": "POST method required"},
        status=405
    )

def home(request):
    dealers = Dealer.objects.all()

    dealer_items = format_html_join(
        "",
        """
        <li>
            <strong>{}</strong> — {}, {}
            <a href="/djangoapp/fetchReviews/dealer/{}">
                Review Dealer
            </a>
        </li>
        """,
        ((d.name, d.city, d.state, d.id) for d in dealers)
    )

    username = (
        request.user.username
        if request.user.is_authenticated
        else "Not logged in"
    )

    page = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Dealership Home</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                background: #f2f4f7;
                margin: 0;
                padding: 30px;
            }
            header {
                background: #183153;
                color: white;
                padding: 25px;
                text-align: center;
            }
            main {
                background: white;
                max-width: 800px;
                margin: 30px auto;
                padding: 25px;
                border-radius: 10px;
            }
            li {
                padding: 15px;
                border-bottom: 1px solid #ddd;
            }
            a {
                margin-left: 15px;
                color: #0759a5;
            }
        </style>
    </head>
    <body>
        <header>
            <h1>Dealership Reviews</h1>
            <p>Welcome, <strong><!--USERNAME--></strong></p>
        </header>
        <main>
            <h2>Available Dealers</h2>
            <ul><!--DEALERS--></ul>
        </main>
    </body>
    </html>
    """

    page = page.replace("<!--DEALERS-->", str(dealer_items))
    page = page.replace(
        "<!--USERNAME-->",
        str(format_html("{}", username))
    )

    return HttpResponse(page)

def dealers_by_state_page(request, state):
    dealers = Dealer.objects.filter(state__iexact=state)

    dealer_items = format_html_join(
        "",
        "<li><strong>{}</strong> — {}, {} "
        "<a href='/djangoapp/fetchReviews/dealer/{}'>Review Dealer</a></li>",
        ((d.name, d.city, d.state, d.id) for d in dealers)
    )

    page = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Dealers by State</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                background: #f2f4f7;
                padding: 30px;
            }
            header {
                background: #183153;
                color: white;
                padding: 25px;
                text-align: center;
            }
            main {
                background: white;
                max-width: 800px;
                margin: 30px auto;
                padding: 25px;
                border-radius: 10px;
            }
            li {
                padding: 15px;
                border-bottom: 1px solid #ddd;
            }
        </style>
    </head>
    <body>
        <header>
            <h1>Dealership Reviews</h1>
            <p>Dealers filtered by state</p>
        </header>
        <main>
            <h2>Dealers in <!--STATE--></h2>
            <ul><!--DEALERS--></ul>
        </main>
    </body>
    </html>
    """

    page = page.replace("<!--STATE-->", str(format_html("{}", state)))
    page = page.replace("<!--DEALERS-->", str(dealer_items))

    return HttpResponse(page)
def dealer_details_page(request, dealer_id):
    dealer = get_object_or_404(Dealer, id=dealer_id)
    reviews = dealer.reviews.all()

    review_items = format_html_join(
        "",
        "<li><strong>{}</strong><p>{}</p></li>",
        ((r.name, r.review) for r in reviews)
    )

    page = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Dealer Details</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                background: #f2f4f7;
                padding: 30px;
            }
            header {
                background: #183153;
                color: white;
                padding: 25px;
                text-align: center;
            }
            main {
                background: white;
                max-width: 800px;
                margin: 30px auto;
                padding: 25px;
                border-radius: 10px;
            }
            li {
                padding: 15px;
                border-bottom: 1px solid #ddd;
            }
        </style>
    </head>
    <body>
        <header>
            <h1>Dealership Reviews</h1>
        </header>
        <main>
            <h2><!--NAME--></h2>
            <p>City: <!--CITY--></p>
            <p>State: <!--STATE--></p>
            <h3>Customer Reviews</h3>
            <ul><!--REVIEWS--></ul>
        </main>
    </body>
    </html>
    """

    page = page.replace("<!--NAME-->", str(format_html("{}", dealer.name)))
    page = page.replace("<!--CITY-->", str(format_html("{}", dealer.city)))
    page = page.replace("<!--STATE-->", str(format_html("{}", dealer.state)))
    page = page.replace("<!--REVIEWS-->", str(review_items))

    return HttpResponse(page)

@csrf_exempt
def post_review_page(request):
    dealers = Dealer.objects.all()

    if request.method == "POST":
        dealer = get_object_or_404(Dealer, id=request.POST.get("dealer"))
        name = request.POST.get("name", "").strip()
        review_text = request.POST.get("review", "").strip()
        purchase = request.POST.get("purchase") == "on"
        purchase_date = request.POST.get("purchase_date") or None

        if name and review_text:
            Review.objects.create(
                dealer=dealer,
                name=name,
                review=review_text,
                purchase=purchase,
                purchase_date=purchase_date
            )

            return HttpResponse(f"""
                <h1>Review Submitted Successfully!</h1>
                <h2>{dealer.name}</h2>
                <p><strong>Name:</strong> {name}</p>
                <p><strong>Review:</strong> {review_text}</p>
                <p><a href="/djangoapp/post-review">Post Another Review</a></p>
            """)

        return HttpResponse("Please enter your name and review.")

    dealer_options = format_html_join(
        "",
        '<option value="{}">{} — {}, {}</option>',
        ((d.id, d.name, d.city, d.state) for d in dealers)
    )

    page = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Post a Review</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                background: #f2f4f7;
                padding: 30px;
            }
            header {
                background: #183153;
                color: white;
                padding: 25px;
                text-align: center;
            }
            main {
                background: white;
                max-width: 650px;
                margin: 30px auto;
                padding: 30px;
                border-radius: 10px;
            }
            input, select, textarea {
                width: 100%;
                padding: 10px;
                margin: 8px 0 18px;
                box-sizing: border-box;
            }
            button {
                background: #183153;
                color: white;
                padding: 12px 25px;
                border: none;
                cursor: pointer;
            }
        </style>
    </head>
    <body>
        <header>
            <h1>Dealership Reviews</h1>
            <p>Post Your Review</p>
        </header>
        <main>
            <h2>Submit a Dealership Review</h2>
            <form method="POST">
                <label>Select Dealer</label>
                <select name="dealer" required><!--DEALERS--></select>

                <label>Your Name</label>
                <input type="text" name="name" placeholder="Enter your name" required>

                <label>Your Review</label>
                <textarea name="review" rows="5" placeholder="Write your review" required></textarea>

                <label>
                    <input type="checkbox" name="purchase" style="width:auto">
                    I purchased a vehicle from this dealer
                </label>

                <label>Purchase Date (optional)</label>
                <input type="date" name="purchase_date">

                <button type="submit">Submit Review</button>
            </form>
        </main>
    </body>
    </html>
    """

    page = page.replace("<!--DEALERS-->", str(dealer_options))
    return HttpResponse(page)