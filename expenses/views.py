from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Sum
from django.http import JsonResponse
from .models import Expense
from datetime import date, datetime
from decimal import Decimal
from calendar import monthrange

@login_required
def expense_list(request):
    today = date.today()
    selected_date = request.GET.get('date')
    filter_date = today

    if selected_date:
        try:
            filter_date = datetime.strptime(selected_date, '%Y-%m-%d').date()
        except ValueError:
            messages.error(request, "Format tanggal salah. Gunakan YYYY-MM-DD.")
            filter_date = today

    # Filter by current user
    expenses = Expense.objects.filter(user=request.user, date=filter_date)
    total = expenses.aggregate(Sum('amount'))['amount__sum'] or Decimal('0.00')

    context = {
        'expenses': expenses,
        'total': total,
        'selected_date': filter_date,
        'today': today,
    }
    return render(request, 'expenses/list.html', context)


@login_required
def add_expense(request):
    if request.method == 'POST':
        desc = request.POST.get('description')
        amt = request.POST.get('amount')
        date_str = request.POST.get('date')

        if not desc or not amt:
            messages.error(request, "Deskripsi dan jumlah wajib diisi.")
            return redirect('expense_list')

        try:
            amount = Decimal(amt.replace(',', ''))
            expense_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except (ValueError, TypeError):
            messages.error(request, "Jumlah atau tanggal tidak valid.")
            return redirect('expense_list')

        # Create expense for current user
        Expense.objects.create(
            user=request.user,
            description=desc,
            amount=amount,
            date=expense_date
        )
        messages.success(request, f"✅ Berhasil menambahkan: {desc} – Rp {amount:,.0f}")
    
    return redirect('expense_list')


@login_required
def edit_expense(request, pk):
    # Only allow editing own expenses
    expense = get_object_or_404(Expense, pk=pk, user=request.user)
    
    if request.method == 'POST':
        desc = request.POST.get('description')
        amt = request.POST.get('amount')
        date_str = request.POST.get('date')

        if not desc or not amt:
            messages.error(request, "Deskripsi dan jumlah wajib diisi.")
            return redirect('expense_list')

        try:
            amount = Decimal(amt.replace(',', ''))
            expense_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except (ValueError, TypeError):
            messages.error(request, "Jumlah atau tanggal tidak valid.")
            return redirect('expense_list')

        expense.description = desc
        expense.amount = amount
        expense.date = expense_date
        expense.save()
        
        messages.success(request, f"✏️ Berhasil mengupdate: {desc}")
        return redirect('expense_list')
    
    context = {
        'expense': expense,
        'today': date.today(),
    }
    return render(request, 'expenses/edit.html', context)


@login_required
def delete_expense(request, pk):
    # Only allow deleting own expenses
    expense = get_object_or_404(Expense, pk=pk, user=request.user)
    
    if request.method == 'POST':
        desc = expense.description
        expense.delete()
        messages.success(request, f"🗑️ Berhasil menghapus: {desc}")
        return redirect('expense_list')
    
    context = {
        'expense': expense,
    }
    return render(request, 'expenses/confirm_delete.html', context)


@login_required
def monthly_summary(request):
    today = date.today()
    
    # Get month and year from request or use current month
    month_str = request.GET.get('month')
    year_str = request.GET.get('year')
    
    if month_str and year_str:
        try:
            selected_month = int(month_str)
            selected_year = int(year_str)
        except ValueError:
            selected_month = today.month
            selected_year = today.year
    else:
        selected_month = today.month
        selected_year = today.year
    
    # Get first and last day of the month
    first_day = date(selected_year, selected_month, 1)
    last_day_num = monthrange(selected_year, selected_month)[1]
    last_day = date(selected_year, selected_month, last_day_num)
    
    # Get all expenses for the month (filtered by current user)
    expenses = Expense.objects.filter(
        user=request.user,
        date__gte=first_day,
        date__lte=last_day
    ).order_by('-date', '-created_at')
    
    # Calculate total
    total = expenses.aggregate(Sum('amount'))['amount__sum'] or Decimal('0.00')
    
    # Group by date for daily breakdown
    daily_totals = expenses.values('date').annotate(
        daily_total=Sum('amount')
    ).order_by('-date')
    
    # Calculate average per day (only counting days with expenses)
    days_with_expenses = daily_totals.count()
    average_per_day = total / days_with_expenses if days_with_expenses > 0 else Decimal('0.00')
    
    # Month navigation
    import calendar
    month_name = calendar.month_name[selected_month]
    
    # Previous and next month calculation
    if selected_month == 1:
        prev_month = 12
        prev_year = selected_year - 1
    else:
        prev_month = selected_month - 1
        prev_year = selected_year
    
    if selected_month == 12:
        next_month = 1
        next_year = selected_year + 1
    else:
        next_month = selected_month + 1
        next_year = selected_year
    
    context = {
        'expenses': expenses,
        'daily_totals': daily_totals,
        'total': total,
        'average_per_day': average_per_day,
        'days_with_expenses': days_with_expenses,
        'selected_month': selected_month,
        'selected_year': selected_year,
        'month_name': month_name,
        'prev_month': prev_month,
        'prev_year': prev_year,
        'next_month': next_month,
        'next_year': next_year,
        'today': today,
    }
    return render(request, 'expenses/monthly.html', context)


def login_view(request):
    if request.user.is_authenticated:
        return redirect('expense_list')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f"Selamat datang, {user.username}! 👋")
            return redirect('expense_list')
        else:
            messages.error(request, "Username atau password salah.")
    
    return render(request, 'expenses/login.html')


def register_view(request):
    if request.user.is_authenticated:
        return redirect('expense_list')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password2 = request.POST.get('password2')
        
        if password != password2:
            messages.error(request, "Password tidak cocok.")
            return render(request, 'expenses/register.html')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username sudah digunakan.")
            return render(request, 'expenses/register.html')
        
        if email and User.objects.filter(email=email).exists():
            messages.error(request, "Email sudah digunakan.")
            return render(request, 'expenses/register.html')
        
        try:
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password
            )
            login(request, user)
            messages.success(request, f"Akun berhasil dibuat! Selamat datang, {username}! 🎉")
            return redirect('expense_list')
        except Exception as e:
            messages.error(request, f"Terjadi kesalahan: {str(e)}")
    
    return render(request, 'expenses/register.html')


def logout_view(request):
    logout(request)
    messages.success(request, "Anda telah logout. Sampai jumpa! 👋")
    return redirect('login')