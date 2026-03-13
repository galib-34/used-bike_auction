from django.urls import path
from .views import ProtectedTestView,BikeListCreateView, BikeDetailView, login_view,register_view,logout_view,add_bike_view



urlpatterns = [
    path('test/', ProtectedTestView.as_view(), name='protected-test'),
    path("bikes/", BikeListCreateView.as_view(), name="bike-list-create"),
    path("bikes/<int:pk>/", BikeDetailView.as_view(), name="bike-detail"),
    path("login/", login_view, name="login"),
    path("register/", register_view, name="register"),
    path("logout/", logout_view, name="logout"),
    path("bikes/add/", add_bike_view, name="add-bike"),

]
