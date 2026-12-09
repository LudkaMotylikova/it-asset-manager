from django.db import models
from datetime import date
from .valuation import ValuationFactory

# Employee inherites from the base model class
# Models are used to define the structure of the database tables and the fields they contain. Each model corresponds to a single table in the database, and each attribute of the model represents a column in that table.
class Employee(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True) # Unique email field
    department = models.CharField(max_length=100)

    # decorator that allows you to define a method that can be accessed like an attribute. In this case, it allows me to get the full name of the employee by accessing the full_name property.
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    # The __str__ method is a special method that is used to define the string representation of an object. In this case, it returns the full name of the employee when the object is printed or converted to a string.
    def __str__(self):
        return self.full_name

# ////////////////////////////////////////////////////////////////////////////

class Asset(models.Model):

    class Category(models.TextChoices):
        LAPTOP = "LAPTOP", "Laptop"
        MONITOR = "MONITOR", "Monitor"
        TABLET = "TABLET", "Tablet"

    name = models.CharField(max_length=150)
    serial_number = models.CharField(max_length=100, unique=True)
    category = models.CharField(
        max_length=20,
        choices=Category.choices
    )
    purchase_price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )
    purchase_date = models.DateField()

    # asset.assigned_to.full_name & employee.assets.all()
    assigned_to = models.ForeignKey(    # ForeignKey is a field that creates a many-to-one relationship between the Asset model and the Employee model. It means that each asset can be assigned to one employee, but an employee can have multiple assets assigned to them.
        Employee,
        on_delete=models.SET_NULL,  # on_delete=models.SET_NULL means that if the related Employee object is deleted, the assigned_to field in the Asset model will be set to NULL. Not assigned to anyone (yet).
        null=True,
        blank=True,
        related_name="assets"
    )

    @property
    def is_available(self):
        return self.assigned_to_id is None

    def __str__(self):
        return self.name

    @property
    def age(self):
        today = date.today()

        years = today.year - self.purchase_date.year

        if (today.month, today.day) < (
            self.purchase_date.month, self.purchase_date.day
        ):
            years -= 1

        return max(0, years)

    @property
    def current_value(self):
        valuation = ValuationFactory.get_valuation(self.category)

        return round(
            valuation.calculate_value(self.purchase_price, self.age), 2
        )

# Encapsulation: the object manages its own data
# and controls how it can be modified.
    def assign(self, employee):
        if not self.is_available:
            raise ValueError("Asset is already assigned.")

        self.assigned_to = employee
        self.save(update_fields=["assigned_to"])

    def release(self):
        if self.is_available:
            raise ValueError("Asset is not assigned.")

        self.assigned_to = None
        self.save(update_fields=["assigned_to"])