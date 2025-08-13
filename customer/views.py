from django.shortcuts import render, redirect,get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth.hashers import make_password
from .models import Recipe,Profile
from django.utils.timezone import now,timedelta
from django.utils import timezone
from .models import CreateOrder,Recipe,Ingredients,RecipeIngredient
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.contrib.auth import authenticate, login
from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.db import transaction

# Create your views here.
def home(request):
    return render(request,'customer/home.html')

#add recipe by admin in the database
def add_recipe(request):
    ingredients = Ingredients.objects.all()

    if request.method == 'POST':
        name = request.POST.get('name')
        price = request.POST.get('price')

        if name and price:
            Recipe.objects.create(name=name, price=price)
        # Get selected ingredients data
        ingredient_ids = request.POST.getlist('ingredient_id')
        quantities = request.POST.getlist('quantity_used')
        units = request.POST.getlist('unit')

        # Use transaction to ensure atomic save
        with transaction.atomic():
            for i, ing_id in enumerate(ingredient_ids):
                if ing_id:
                    ingredient = Ingredients.objects.get(id=ing_id)
                    qty = quantities[i]
                    unit = units[i]
                    RecipeIngredient.objects.create(
                        recipe=recipe,
                        ingredient=ingredient,
                        quantity_used=qty,
                        unit=unit
                    )


        return redirect('admin_dashboard')
    recipes = Recipe.objects.all()
    return render(request, 'customer/add_recipe.html', {'recipes': recipes,'ingredients': ingredients})

#delete recipe if it is no longer provided in that restaurant
def delete_recipe(request, recipe_id):
    recipe = get_object_or_404(Recipe, id=recipe_id)
    recipe.delete()
    return redirect('add_recipe')  # Go back to the recipe list page

#status for showing recipe availability for it to be displayed in the customer menu or not
def toggle_status(request, recipe_id):
    recipe = get_object_or_404(Recipe, id=recipe_id)
    if request.method == 'POST':
        # Flip status
        recipe.status = not recipe.status
        recipe.save()
    return redirect('add_recipe')

#menu which shows the available recipes
def menu(request):
    available_recipes = Recipe.objects.filter(status=True)
    return render(request, 'customer/menu.html', {'recipes': available_recipes})

#showing available recipes and give admin ability to add it in the customer menu or remove it when it is over
def available_recipes_admin(request):
    recipes = Recipe.objects.filter(status=True)
    return render(request, 'customer/available_recipes_admin.html', {'recipes': recipes})

#user registration by the admin
def register_user(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = make_password(request.POST['password'])
        role = request.POST['role']

        user = User.objects.create(username=username, password=password, is_staff=True)
        Profile.objects.create(user=user, role=role)
        return redirect('register_user')

    staff_members = Profile.objects.select_related('user').all()
    return render(request, 'customer/register_user.html', {
        'staff_members': staff_members
    })

# order processing
def create_order(request):
    recipes = Recipe.objects.filter(status=True)  # Only available ones

    if request.method == 'POST':
        selected_ids = request.POST.getlist('recipes')
        selected_recipes = Recipe.objects.filter(id__in=selected_ids)
        total_price = sum(r.price for r in selected_recipes)

        request.session['order'] = {
            'recipe_ids': selected_ids,
            'total_price': str(total_price),
            'timestamp': str(now()),
        }
        return redirect('confirm_order')  # redirect to a confirmation page

    return render(request, 'customer/create_order.html', {'recipes': recipes})

# #create order
@login_required
def process_order(request):
    if request.method == 'POST':
        recipe_ids = request.POST.getlist('recipes')
        selected_recipes = Recipe.objects.filter(id__in=recipe_ids)
        total_price = sum(recipe.price for recipe in selected_recipes)

        order = CreateOrder.objects.create(
            cashier=request.user,
            total_price=total_price
        )
        order.recipes.set(selected_recipes)
        order.save()

        return redirect('ticket', order_id=order.id)

    recipes = Recipe.objects.filter(status=True)
    return render(request, 'customer/order_process.html', {'recipes': recipes})

@login_required
def ticket(request, order_id):
    order = CreateOrder.objects.get(id=order_id)
    return render(request, 'customer/ticket.html', {'order': order})

#report generation
@login_required
def transaction_report(request):
    report_type = request.GET.get('type', 'daily')
    today = timezone.now().date()
    start = end = None

    if report_type == 'daily':
        start = today
        end = today + timedelta(days=1)
    elif report_type == 'weekly':
        start = today - timedelta(days=today.weekday())  # Monday
        end = start + timedelta(days=7)
    elif report_type == 'monthly':
        start = today.replace(day=1)
        next_month = start + timedelta(days=32)
        end = next_month.replace(day=1)

    orders = CreateOrder.objects.filter(created_at__range=(start, end))
    total_amount = orders.aggregate(Sum('total_price'))['total_price__sum'] or 0

    return render(request, 'customer/report.html', {
        'orders': orders,
        'total_amount': total_amount,
        'report_type': report_type,
        'start': start,
        'end': end
    })
#cashier dashboard
@login_required
def cashier_dashboard(request):
    return render(request, 'customer/cashier_dashboard.html')

#admin login
def admin_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)

        if user is not None and user.is_staff:  # Make sure it's an admin/staff
            login(request, user)
            return redirect('admin_dashboard')  # Replace with your admin dashboard URL name
        else:
            messages.error(request, 'Invalid credentials or not an admin.')

    return render(request, 'customer/admin_login.html')

#admin dashboard
def is_admin(user):
    return user.is_authenticated and user.is_staff

@user_passes_test(is_admin)
def admin_dashboard(request):
    return render(request, 'customer/admin_dashboard.html')

