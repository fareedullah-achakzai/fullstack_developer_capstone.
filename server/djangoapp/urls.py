from django.urls import path
from . import views

urlpatterns = [
    path("login", views.login_user, name="login"),
    path("logout", views.logout_user, name="logout"),
    path("fetchReviews/dealer/<int:dealer_id>", views.get_dealer_reviews, name="get_dealer_reviews"),
    path("fetchDealers", views.get_all_dealers, name="get_all_dealers"),
    path("fetchDealer/<int:dealer_id>", views.get_dealer_by_id, name="get_dealer_by_id"),
    path("fetchDealers/<str:state>", views.get_dealers_by_state, name="get_dealers_by_state"),
    path("getallcarmakes", views.get_all_car_makes, name="get_all_car_makes"),
    path("analyzereview", views.analyze_review, name="analyze_review"),
    path("dealers/state/<str:state>", views.dealers_by_state_page, name="dealers_by_state_page"),
    path("dealer/details/<int:dealer_id>", views.dealer_details_page, name="dealer_details_page"),
    path("post-review", views.post_review_page, name="post_review_page"),
]


