from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from django.db.models import Sum
from .models import Expense

@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ('user', 'description', 'amount', 'date', 'created_at')
    list_filter = ('user', 'date', 'created_at')
    search_fields = ('description', 'user__username')
    date_hierarchy = 'date'
    ordering = ('-date', '-created_at')
    list_per_page = 50
    
    # Fields to show when editing
    fields = ('user', 'description', 'amount', 'date')
    
    # Auto-populate user field with current user when adding
    def save_model(self, request, obj, form, change):
        if not change:  # If creating new object
            if not obj.user:
                obj.user = request.user
        super().save_model(request, obj, form, change)
    
    # Filter queryset to show only current user's expenses for non-superusers
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        return qs.filter(user=request.user)
    
    # Limit user choices for non-superusers
    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "user":
            if not request.user.is_superuser:
                kwargs["queryset"] = User.objects.filter(pk=request.user.pk)
        return super().formfield_for_foreignkey(db_field, request, **kwargs)
    
    # Custom actions
    actions = ['mark_as_today']
    
    @admin.action(description='Ubah tanggal ke hari ini')
    def mark_as_today(self, request, queryset):
        from datetime import date
        updated = queryset.update(date=date.today())
        self.message_user(request, f'{updated} pengeluaran berhasil diubah ke hari ini.')


# Customize User admin to show expense count
class ExpenseInline(admin.TabularInline):
    model = Expense
    extra = 0
    fields = ('description', 'amount', 'date')
    can_delete = True
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.order_by('-date')[:10]  # Show only last 10


# Unregister original User admin and register custom one
admin.site.unregister(User)

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    inlines = [ExpenseInline]
    
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'expense_count', 'total_expenses')
    
    def expense_count(self, obj):
        return obj.expenses.count()
    expense_count.short_description = 'Jumlah Pengeluaran'
    
    def total_expenses(self, obj):
        total = obj.expenses.aggregate(total=Sum('amount'))['total'] or 0
        return f"Rp {total:,.0f}"
    total_expenses.short_description = 'Total Pengeluaran'
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        # Add annotation for better performance
        return qs.prefetch_related('expenses')


# Customize admin site
admin.site.site_header = "UangSaku Admin"
admin.site.site_title = "UangSaku Admin Portal"
admin.site.index_title = "Selamat datang di UangSaku Admin"