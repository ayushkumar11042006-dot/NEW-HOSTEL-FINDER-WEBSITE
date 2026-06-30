from django.urls import path
from . import views

app_name = 'hostels'

urlpatterns = [
    path('', views.home, name='home'),
    path('search/', views.search_hostels, name='search'),
    path('hostel/<int:pk>/', views.hostel_detail, name='detail'),
    path('hostel/<int:pk>/review/', views.submit_review, name='submit_review'),
    path('hostel/<int:pk>/contact/', views.contact_hostel, name='contact_hostel'),
    path('hostel/<int:pk>/favorite/', views.toggle_favorite, name='toggle_favorite'),
    path('list-hostel/', views.list_hostel, name='list_hostel'),
    path('login/', views.login_register_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('my-listings/', views.my_listings_view, name='my_listings'),
    path('edit-listing/<int:pk>/', views.edit_listing_view, name='edit_listing'),
]
