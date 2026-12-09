from django.db import models
from django.http import HttpResponse
from django.utils.html import format_html_join


class Dealer(models.Model):
    name = models.CharField(max_length=200)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Review(models.Model):
    dealer = models.ForeignKey(
        Dealer,
        on_delete=models.CASCADE,
        related_name="reviews"
    )
    name = models.CharField(max_length=100)
    review = models.TextField()
    purchase = models.BooleanField(default=True)
    purchase_date = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"Review for {self.dealer.name}"


class CarMake(models.Model):
    make = models.CharField(max_length=100)

    def __str__(self):
        return self.make


class CarModel(models.Model):
    name = models.CharField(max_length=100)
    car_make = models.ForeignKey(
        CarMake,
        on_delete=models.CASCADE,
        related_name="models"
    )

    def __str__(self):
        return self.name

def post_review_page(request):
    dealers = Dealer.objects.all()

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
            <form>
                <label>Select Dealer</label>
                <select required><!--DEALERS--></select>

                <label>Your Name</label>
                <input type="text" placeholder="Enter your name" required>

                <label>Your Review</label>
                <textarea rows="5" placeholder="Write your review" required></textarea>

                <label>
                    <input type="checkbox" style="width:auto">
                    I purchased a vehicle from this dealer
                </label>

                <label>Purchase Date (optional)</label>
                <input type="date">

                <button type="button">Submit Review</button>
            </form>
        </main>
    </body>
    </html>
    """

    page = page.replace("<!--DEALERS-->", str(dealer_options))
    return HttpResponse(page)

