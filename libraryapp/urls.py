from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('books/', views.book_list, name='book_list'),
    path('book/<int:book_id>/', views.book_detail, name='book_detail'),
    path('book/add/', views.add_book, name='add_book'),
    path('book/edit/<int:book_id>/', views.edit_book, name='edit_book'),
    path('book/delete/<int:book_id>/', views.delete_book, name='delete_book'),
    path('search/', views.search_books, name='search_books'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register_view, name='register'),
    path('borrow/<int:book_id>/', views.borrow_request, name='borrow_request'),
    path('borrow/status/', views.borrow_status, name='borrow_status'),
    path('borrow/history/', views.borrow_history, name='borrow_history'),
    path('dashboard/user/', views.user_dashboard, name='user_dashboard'),
    path('dashboard/admin/', views.admin_dashboard, name='admin_dashboard'),
    path('requests/', views.manage_borrow_requests, name='manage_borrow_requests'),
    path('request/approve/<int:request_id>/', views.approve_request, name='approve_request'),
    path('request/decline/<int:request_id>/', views.decline_request, name='decline_request'),
    path('request/return/<int:request_id>/', views.mark_as_returned, name='mark_as_returned'),
    path('users/', views.manage_users, name='manage_users'),
    path('categories/', views.manage_categories, name='manage_categories'),
    path('authors/', views.manage_authors, name='manage_authors'),
]
