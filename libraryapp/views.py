from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from .models import Book, BorrowRequest
from .forms import UserRegisterForm, BookForm, BorrowRequestForm
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from django.utils import timezone
from .models import Author, Category
from django.contrib.auth.models import User

def home(request):
    return render(request, 'libraryapp/home.html')

from django.db.models import Q

def book_list(request):
    books = Book.objects.all()
    categories = Category.objects.all()
    authors = Author.objects.all()
    search_query = request.GET.get('q')
    category_id = request.GET.get('category')
    author_id = request.GET.get('author')

    if search_query:
        books = books.filter(title__icontains=search_query)

    if category_id and category_id != 'all':
        books = books.filter(category__id=category_id)

    if author_id and author_id != 'all':
        books = books.filter(author__id=author_id)

    context = {
        'books': books,
        'categories': categories,
        'authors': authors,
        'search_query': search_query,
        'selected_category': category_id,
        'selected_author': author_id,
    }
    return render(request, 'libraryapp/book_list.html', context)


def book_detail(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    return render(request, 'libraryapp/book_detail.html', {'book': book})

def register_view(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Account created successfully! You can now log in.')
            return redirect('login')
    else:
        form = UserRegisterForm()
    return render(request, 'libraryapp/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('user_dashboard')
        else:
            messages.error(request, 'Invalid credentials!')
    return render(request, 'libraryapp/login.html')

@staff_member_required
def add_book(request):
    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Book added successfully.')
            return redirect('book_list')
    else:
        form = BookForm()
    return render(request, 'libraryapp/add_book.html', {'form': form})

@staff_member_required
def edit_book(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    form = BookForm(request.POST or None, request.FILES or None, instance=book)
    if form.is_valid():
        form.save()
        messages.success(request, 'Book updated successfully.')
        return redirect('book_list')
    return render(request, 'libraryapp/edit_book.html', {'form': form})

@staff_member_required
def delete_book(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    book.delete()
    messages.success(request, 'Book deleted.')
    return redirect('book_list')

@staff_member_required
def admin_dashboard(request):
    active = BorrowRequest.objects.filter(status='approved').count()
    overdue = BorrowRequest.objects.filter(status='approved', return_due_date__lt=timezone.now().date()).count()
    pending = BorrowRequest.objects.filter(status='pending').count()
    total_books = Book.objects.count()
    return render(request, 'libraryapp/dashboard_admin.html', {
        'active': active,
        'overdue': overdue,
        'pending': pending,
        'total_books': total_books
    })

def search_books(request):
    query = request.GET.get('q')
    books = Book.objects.filter(title__icontains=query) if query else []
    return render(request, 'libraryapp/search_results.html', {'books': books, 'query': query})

@staff_member_required
def manage_users(request):
    users = User.objects.all()
    return render(request, 'libraryapp/manage_users.html', {'users': users})

@staff_member_required
def manage_categories(request):
    categories = Category.objects.all()
    return render(request, 'libraryapp/manage_categories.html', {'categories': categories})

@staff_member_required
def manage_authors(request):
    authors = Author.objects.all()
    return render(request, 'libraryapp/manage_authors.html', {'authors': authors})

@staff_member_required
def manage_borrow_requests(request):
    requests = BorrowRequest.objects.all().order_by('-request_date')
    return render(request, 'libraryapp/manage_requests.html', {'requests': requests})

@staff_member_required
def approve_request(request, request_id):
    req = get_object_or_404(BorrowRequest, id=request_id)
    req.status = 'approved'
    req.borrow_date = timezone.now().date()
    req.return_due_date = req.borrow_date + timezone.timedelta(days=7)
    req.book.available = False
    req.book.save()
    req.save()
    messages.success(request, 'Request approved.')
    return redirect('manage_borrow_requests')

@staff_member_required
def decline_request(request, request_id):
    req = get_object_or_404(BorrowRequest, id=request_id)
    req.status = 'declined'
    req.save()
    messages.success(request, 'Request declined.')
    return redirect('manage_borrow_requests')

@staff_member_required
def mark_as_returned(request, request_id):
    req = get_object_or_404(BorrowRequest, id=request_id)
    req.status = 'returned'
    req.return_date = timezone.now().date()
    req.book.available = True
    req.book.save()
    req.save()
    messages.success(request, 'Marked as returned.')
    return redirect('manage_borrow_requests')

@login_required
def user_dashboard(request):
    borrowings = BorrowRequest.objects.filter(user=request.user).order_by('-request_date')
    return render(request, 'libraryapp/dashboard_user.html', {'borrowings': borrowings})

@login_required
def borrow_status(request):
    requests = BorrowRequest.objects.filter(user=request.user).order_by('-request_date')
    return render(request, 'libraryapp/borrow_status.html', {'requests': requests})

@login_required
def borrow_history(request):
    history = BorrowRequest.objects.filter(user=request.user, status='returned').order_by('-return_date')
    return render(request, 'libraryapp/borrow_history.html', {'history': history})

def logout_view(request):
    logout(request)
    return redirect('home')

@login_required
def borrow_request(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    if not book.available:
        messages.error(request, 'This book is currently not available.')
        return redirect('book_list')

    if request.method == 'POST':
        form = BorrowRequestForm(request.POST)
        if form.is_valid():
            borrow = form.save(commit=False)
            borrow.user = request.user
            borrow.book = book
            borrow.save()
            messages.success(request, 'Borrow request submitted!')
            return redirect('borrow_status')
    else:
        form = BorrowRequestForm()

    return render(request, 'libraryapp/borrow_request.html', {'form': form, 'book': book})
