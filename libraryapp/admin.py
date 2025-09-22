from django.contrib import admin
from .models import Author, Category, Book, BorrowRequest

@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)

# Register Book
@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'author', 'category', 'available')
    list_filter = ('available', 'category')
    search_fields = ('title', 'author__name')
    list_editable = ('available',)

# Register Borrow Request
@admin.register(BorrowRequest)
class BorrowRequestAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'book', 'status', 'request_date', 'borrow_date', 'return_due_date', 'return_date')
    list_filter = ('status',)
    search_fields = ('user__username', 'book__title')
