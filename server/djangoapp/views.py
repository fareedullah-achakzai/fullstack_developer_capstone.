
import json

from django.http import JsonResponse, HttpResponse
from django.utils.html import format_html, format_html_join
from django.contrib.auth import authenticate, login, logout
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import get_object_or_404, redirect
from .models import Dealer, CarMake, Review


def login_user(request):
    if request.method == "GET":
        page = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Login</title>
            <style>
                body {
                    font-family: Arial, sans-serif;
                    background: #f2f4f7;
                    padding: 30px;
                }
                main {
                    background: white;
                    max-width: 400px;
                    margin: 50px auto;
                    padding: 30px;
                    border-radius: 10px;
                }
                input {
                    width: 100%;
                    padding: 12px;
                    margin: 10px 0 20px;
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
            <main>
                <h1>Dealership Login</h1>
                <form method="POST">
                    <input type="hidden" name="csrfmiddlewaretoken"
                    value="<!--CSRF-->">

                    <label>Username</label>
                    <input type="text" name="username"
                    placeholder="Enter username" required>

                    <label>Password</label>
                    <input type="password" name="password"
                    placeholder="Enter password" required>

                    <button type="submit">Login</button>
                </form>
                <p><a href="/">Back to Home</a></p>
            </main>
        </body>
        </html>
        """

        from django.middleware.csrf import get_token
        page = page.replace("<!--CSRF-->", get_token(request))
        return HttpResponse(page)

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")

        # Also support the original JSON login API.
        if request.content_type == "application/json":
            try:
                data = json.loads(request.body)
                username = data.get("userName", "")
                password = data.get("password", "")
            except (json.JSONDecodeError, TypeError):
                return JsonResponse({"error": "Invalid JSON"}, status=400)

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)

            if request.content_type == "application/json":
                return JsonResponse({
                    "userName": user.username,
                    "status": "Authenticated"
                })

            return redirect("/")

        if request.content_type == "application/json":
            return JsonResponse({
                "userName": "",
                "status": "Invalid credentials"
            }, status=401)

        return HttpResponse(
            "<h2>Invalid username or password.</h2>"
            '<p><a href="/djangoapp/login">Try again</a></p>'
        )

    return JsonResponse({"error": "Method not allowed"}, status=405)


def logout_user(request):
    logout(request)
    return redirect("/")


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
            <a href="/djangoapp/dealer/details/{}">View Details</a>
            |
            <a href="/djangoapp/fetchReviews/dealer/{}">Review Dealer API</a>
        </li>
        """,
        ((d.name, d.city, d.state, d.id, d.id) for d in dealers)
    )

    if request.user.is_authenticated:
        username = request.user.username
        account_links = format_html(
            '<p>Welcome, <strong>{}</strong></p>'
            '<p><a href="/djangoapp/logout">Logout</a></p>',
            username
        )
    else:
        account_links = format_html(
            '<p>Welcome, <strong>Guest</strong></p>'
            '<p><a href="/djangoapp/login">Login</a></p>'
        )

    page = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Dealership Reviews</title>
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
                margin-left: 8px;
                color: #0759a5;
            }
        </style>
    </head>
    <body>
        <header>
            <h1>Dealership Reviews</h1>
            <div><!--ACCOUNT--></div>
        </header>
        <main>
            <h2>Available Dealers</h2>
            <ul><!--DEALERS--></ul>
            <p><a href="/djangoapp/post-review">Post a Review</a></p>
            <p><a href="/admin/">Admin Panel</a></p>
        </main>
    </body>
    </html>
    """

    page = page.replace("<!--ACCOUNT-->", str(account_links))
    page = page.replace("<!--DEALERS-->", str(dealer_items))

    return HttpResponse(page)


def dealers_by_state_page(request, state):
    dealers = Dealer.objects.filter(state__iexact=state)

    dealer_items = format_html_join(
        "",
        "<li><strong>{}</strong> — {}, "
        "<a href='/djangoapp/fetchReviews/dealer/{}'>Review Dealer</a></li>",
        ((d.name, d.city, d.state, d.id) for d in dealers)
    )

    page = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Dealers by State</title>
    </head>
    <body>
        <h1>Dealership Reviews</h1>
        <h2>Dealers in <!--STATE--></h2>
        <ul><!--DEALERS--></ul>
        <p><a href="/">Home</a></p>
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
    </head>
    <body>
        <h1>Dealership Reviews</h1>
        <h2><!--NAME--></h2>
        <p>City: <!--CITY--></p>
        <p>State: <!--STATE--></p>
        <h3>Customer Reviews</h3>
        <ul><!--REVIEWS--></ul>
        <p><a href="/">Home</a></p>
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
            review = Review.objects.create(
                dealer=dealer,
                name=name,
                review=review_text,
                purchase=purchase,
                purchase_date=purchase_date
            )

            return HttpResponse(
                "<h1>Review Submitted Successfully!</h1>"
                f"<h2>{format_html('{}', dealer.name)}</h2>"
                f"<p><strong>Name:</strong> {format_html('{}', name)}</p>"
                f"<p><strong>Review:</strong> {format_html('{}', review_text)}</p>"
                '<p><a href="/djangoapp/post-review">Post Another Review</a></p>'
                '<p><a href="/">Home</a></p>'
            )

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
        <main>
            <h1>Submit a Dealership Review</h1>
            <form method="POST">
                <label>Select Dealer</label>
                <select name="dealer" required><!--DEALERS--></select>

                <label>Your Name</label>
                <input type="text" name="name" required>

                <label>Your Review</label>
                <textarea name="review" rows="5" required></textarea>

                <label>
                    <input type="checkbox" name="purchase" style="width:auto">
                    I purchased a vehicle from this dealer
                </label>

                <label>Purchase Date (optional)</label>
                <input type="date" name="purchase_date">

                <button type="submit">Submit Review</button>
            </form>
            <p><a href="/">Home</a></p>
        </main>
    </body>
    </html>
    """

    page = page.replace("<!--DEALERS-->", str(dealer_options))
    return HttpResponse(page)
