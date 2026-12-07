from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib import messages
from django.contrib.auth import logout
from .models import BankAccount, Transaction
from django.db import models


def home(request):
    return render(request, 'home.html')


def login_page(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password')

    return render(request, 'login.html')


@login_required(login_url='login')

def view_balance(request):
    account, created = BankAccount.objects.get_or_create(
        user=request.user
    )

    return render(request, 'view_balance.html', {
        'account': account
    })

@login_required(login_url='login')
def dashboard(request):

    account, created = BankAccount.objects.get_or_create(
        user=request.user
    )

    total_deposit = Transaction.objects.filter(
        account=account,
        transaction_type='DEPOSIT'
    ).aggregate(total=models.Sum('amount'))['total'] or 0

    total_withdraw = Transaction.objects.filter(
        account=account,
        transaction_type='WITHDRAW'
    ).aggregate(total=models.Sum('amount'))['total'] or 0

    return render(request, 'dashboard.html', {
        'account': account,
        'total_deposit': total_deposit,
        'total_withdraw': total_withdraw,
        'current_balance': account.balance,
        'username': request.user.username
    })
def logout_page(request):
    logout(request)
    return redirect('login')






@login_required(login_url='login')
def deposit_money(request):
    account, created = BankAccount.objects.get_or_create(
        user=request.user
    )

    if request.method == 'POST':
        amount = request.POST.get('amount', '').strip()

        from decimal import Decimal, InvalidOperation

        try:
            deposit = Decimal(amount)

            if deposit <= 0:
                messages.error(request, 'Enter a valid amount')
            else:
                account.balance += deposit
                account.save()

                Transaction.objects.create(
                    account=account,
                    transaction_type='DEPOSIT',
                    amount=deposit
                )

                messages.success(request, 'Deposit successful!')
                return redirect('view_balance')

        except (InvalidOperation, ValueError):
            messages.error(request, 'Please enter a valid amount')

    return render(request, 'deposit.html')


@login_required(login_url='login')
def withdraw_money(request):
    account, created = BankAccount.objects.get_or_create(
        user=request.user
    )

    if request.method == 'POST':
        amount = request.POST.get('amount', '').strip()

        from decimal import Decimal, InvalidOperation

        try:
            withdraw = Decimal(amount)

            if withdraw <= 0:
                messages.error(request, 'Enter a valid amount')

            elif withdraw > account.balance:
                messages.error(request, 'Insufficient balance')

            else:
                account.balance -= withdraw
                account.save()

                Transaction.objects.create(
                    account=account,
                    transaction_type='WITHDRAW',
                    amount=withdraw
                )

                messages.success(request, 'Withdraw successful!')
                return redirect('view_balance')

        except (InvalidOperation, ValueError):
            messages.error(request, 'Invalid amount')

    return render(request, 'withdraw.html')



@login_required(login_url='login')
def transaction_history(request):
    account, created = BankAccount.objects.get_or_create(
        user=request.user
    )

    transactions = Transaction.objects.filter(
        account=account
    ).order_by('-created_at')

    transaction_type = request.GET.get('type', '')
    search = request.GET.get('search', '')

    if transaction_type:
        transactions = transactions.filter(
            transaction_type=transaction_type
        )

    if search:
        transactions = transactions.filter(
            amount__icontains=search
        )

    # Total Deposit
    total_deposit = Transaction.objects.filter(
        account=account,
        transaction_type='DEPOSIT'
    ).aggregate(total=models.Sum('amount'))['total'] or 0

    # Total Withdraw
    total_withdraw = Transaction.objects.filter(
        account=account,
        transaction_type='WITHDRAW'
    ).aggregate(total=models.Sum('amount'))['total'] or 0

    return render(request, 'transaction_history.html', {
        'transactions': transactions,
        'total_deposit': total_deposit,
        'total_withdraw': total_withdraw,
        'current_balance': account.balance
    })

