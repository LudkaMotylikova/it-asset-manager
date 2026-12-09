from django.shortcuts import render
from django.http import HttpResponse
from django.db.models import Sum
from .models import Asset, Employee
from .forms import EmployeeForm, AssetForm
from django.shortcuts import redirect
from django.shortcuts import get_object_or_404
from django.contrib import messages
from django.views.decorators.http import require_POST
from .forms import EmployeeForm, AssetForm, AssetAssignForm

# Create views here.

# Asset.objects.count() -> class Asset(models.Model):
#                               objects = models.Manager()
# objects is Manager -> Manager is a class from Django that helps me to communicate with the db.
def dashboard(request):
    assets = Asset.objects.all()

    total_assets = assets.count()
    assigned_assets = assets.filter(assigned_to__isnull=False).count()
    available_assets = total_assets - assigned_assets

    total_value = assets.aggregate(
        Sum("purchase_price", default=0)
    )["purchase_price__sum"]

    # Calculates the current value and depreciation of all assets.
    current_value = sum(asset.current_value for asset in assets)
    depreciation = total_value - current_value

    # Calculates the percentage of assigned assets.
    utilization = round(assigned_assets / total_assets * 100) if total_assets else 0

    # Calculates the percentage of remaining asset value.
    value_percentage = round(current_value / total_value * 100) if total_value else 0

    context = {
        "title": "IT Asset Manager",
        "total_assets": total_assets,
        "assigned_assets": assigned_assets,
        "available_assets": available_assets,
        "total_value": total_value,
        "current_value": current_value,
        "depreciation": depreciation,
        "utilization": utilization,
        "value_percentage": value_percentage,
        "assets": assets,
    }

    return render(request, "inventory/dashboard.html", context)

def employees(request):
    context = {
        "title": "Employee Management",
        "employees": Employee.objects.all(),    # SELECT * FROM inventory_employee;
    }
    # render -> linkink HTML to data
    return render(request, "inventory/employees.html", context)

# Displays all assets and filters them by name when a search is entered.
# HTMX request.GET.get("search", "") retrieves the value of the "search" parameter from the GET request.
# If the parameter is not present, it defaults to an empty string. 
# This allows the view to filter assets based on user input in a search field.
def assets(request):
    search = request.GET.get("search", "")
    assets = Asset.objects.all()

    if search:
        assets = assets.filter(name__icontains=search)  # HTMX search small+big letters

    context = {
        "title": "Asset Management",
        "assets": assets,
    }
    # Returns only the asset table for HTMX search requests.
    if request.headers.get("HX-Request") == "true" and request.headers.get("HX-Boosted") != "true":
        return render(request, "inventory/asset_table.html", context)

    return render(request, "inventory/assets.html", context)

# form for employees
def employee_create(request):
    if request.method == "POST":
        form = EmployeeForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect("inventory:employees")
    else:
        form = EmployeeForm()

    context = {
        "title": "Add Employee",
        "form": form,
    }

    return render(request, "inventory/employee_form.html", context)

def employee_update(request, pk):   # Primary key – ID of an employee
    employee = get_object_or_404(Employee, pk=pk)   # get_object_or_404 is searching employee in DB

    if request.method == "POST":
        form = EmployeeForm(request.POST, instance=employee)    # instance=employee is updating existing object (employee)

        if form.is_valid():
            form.save()
            return redirect("inventory:employees")
    else:
        form = EmployeeForm(instance=employee)

    context = {
        "title": "Edit Employee",
        "form": form,
    }

    return render(request, "inventory/employee_form.html", context)

def employee_delete(request, pk):
    employee = get_object_or_404(Employee, pk=pk)

    if request.method == "POST":
        employee.delete()
        return redirect("inventory:employees")

    context = {
        "title": "Delete Employee",
        "employee": employee,
    }

    return render(request, "inventory/employee_confirm_delete.html", context)

# form for assets
def asset_create(request):
    if request.method == "POST":
        form = AssetForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect("inventory:assets")
    else:
        form = AssetForm()

    context = {
        "title": "Add Asset",
        "form": form,
    }

    return render(request, "inventory/asset_form.html", context)

def asset_update(request, pk):
    asset = get_object_or_404(Asset, pk=pk)

    if request.method == "POST":
        form = AssetForm(request.POST, instance=asset)

        if form.is_valid():
            form.save()
            return redirect("inventory:assets")
    else:
        form = AssetForm(instance=asset)

    context = {
        "title": "Edit Asset",
        "form": form,
    }

    return render(request, "inventory/asset_form.html", context)


def asset_delete(request, pk):
    asset = get_object_or_404(Asset, pk=pk)

    if request.method == "POST":
        asset.delete()
        return redirect("inventory:assets")

    context = {
        "title": "Delete Asset",
        "asset": asset,
    }

    return render(request, "inventory/asset_confirm_delete.html", context)

# Releases an asset and returns the updated table when using HTMX.
@require_POST
def asset_release(request, pk):
    asset = get_object_or_404(Asset, pk=pk)

    try:
        asset.release()
        messages.success(request, "Asset released successfully.")
    except ValueError as error:
        messages.error(request, str(error))

    if request.headers.get("HX-Request") == "true":
        search = request.POST.get("search", "")
        assets = Asset.objects.all()

        # Keeps the current search filter after releasing an asset.
        if search:
            assets = assets.filter(name__icontains=search)

        # Includes success or error messages in the HTMX response.
        context = {
            "assets": assets,
            "show_messages": True,
        }

        return render(request, "inventory/asset_table.html", context)

    return redirect("inventory:assets")

# Assigns an asset to the selected employee and handles errors.
def asset_assign(request, pk):
    asset = get_object_or_404(Asset, pk=pk)

    if request.method == "POST":
        form = AssetAssignForm(request.POST)

        if form.is_valid():
            try:
                employee = form.cleaned_data["employee"]
                asset.assign(employee)
                messages.success(request, "Asset assigned successfully.")
                return redirect("inventory:assets")
            except ValueError as error:
                messages.error(request, str(error))
    else:
        form = AssetAssignForm()

    context = {
        "title": "Assign Asset",
        "asset": asset,
        "form": form,
    }

    return render(request, "inventory/asset_assign.html", context)
