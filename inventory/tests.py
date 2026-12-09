from django.test import TestCase

from datetime import date
from decimal import Decimal

from django.test import TestCase, SimpleTestCase
from django.urls import reverse

from .models import Employee, Asset
from .valuation import (
    LaptopValuation,
    MonitorValuation,
    TabletValuation,
    ValuationFactory,
)


# Tests employee model functionality.
class EmployeeTests(TestCase):

    def test_full_name(self):
        employee = Employee(
            first_name="John",
            last_name="Smith"
        )

        self.assertEqual(employee.full_name, "John Smith")


# Tests asset model and assignment functionality.
class AssetTests(TestCase):

    def setUp(self):
        self.employee = Employee.objects.create(
            first_name="John",
            last_name="Smith",
            email="john@example.com",
            department="IT"
        )

        self.asset = Asset.objects.create(
            name="Dell Latitude",
            serial_number="TEST-001",
            category=Asset.Category.LAPTOP,
            purchase_price=Decimal("1200.00"),
            purchase_date=date(2020, 1, 1)
        )

    # Checks if the asset age is calculated correctly.
    def test_asset_age(self):
        expected_age = date.today().year - 2020

        self.assertEqual(self.asset.age, expected_age)

    # Checks if a new asset is available.
    def test_asset_availability(self):
        self.assertTrue(self.asset.is_available)

    # Checks if an asset can be assigned to an employee.
    def test_assign_asset(self):
        self.asset.assign(self.employee)
        self.asset.refresh_from_db()

        self.assertEqual(self.asset.assigned_to, self.employee)
        self.assertFalse(self.asset.is_available)

    # Checks if an asset can be released.
    def test_release_asset(self):
        self.asset.assign(self.employee)
        self.asset.release()
        self.asset.refresh_from_db()

        self.assertIsNone(self.asset.assigned_to)
        self.assertTrue(self.asset.is_available)

    # Prevents assigning an already assigned asset.
    def test_assign_unavailable_asset(self):
        self.asset.assign(self.employee)

        with self.assertRaises(ValueError):
            self.asset.assign(self.employee)

    # Prevents releasing an available asset.
    def test_release_available_asset(self):
        with self.assertRaises(ValueError):
            self.asset.release()


# Tests valuation strategies and the Factory Pattern.
class ValuationTests(SimpleTestCase):

    # Checks laptop depreciation.
    def test_laptop_valuation(self):
        valuation = LaptopValuation()

        result = valuation.calculate_value(
            Decimal("1000.00"), 2
        )

        self.assertEqual(result, Decimal("562.50"))

    # Checks monitor depreciation.
    def test_monitor_valuation(self):
        valuation = MonitorValuation()

        result = valuation.calculate_value(
            Decimal("1000.00"), 2
        )

        self.assertEqual(result, Decimal("810.00"))

    # Checks tablet depreciation.
    def test_tablet_valuation(self):
        valuation = TabletValuation()

        result = valuation.calculate_value(
            Decimal("1000.00"), 2
        )

        self.assertEqual(result, Decimal("490.00"))

    # Checks if the factory returns the correct valuation objects.
    def test_valuation_factory(self):
        self.assertIsInstance(
            ValuationFactory.get_valuation("LAPTOP"),
            LaptopValuation
        )

        self.assertIsInstance(
            ValuationFactory.get_valuation("MONITOR"),
            MonitorValuation
        )

        self.assertIsInstance(
            ValuationFactory.get_valuation("TABLET"),
            TabletValuation
        )

    # Checks the integration of the asset model and valuation factory.
    def test_asset_current_value(self):
        asset = Asset(
            category=Asset.Category.LAPTOP,
            purchase_price=Decimal("1200.00"),
            purchase_date=date(date.today().year - 2, 1, 1)
        )

        self.assertEqual(asset.current_value, Decimal("675.00"))


# Tests whether application pages load successfully.
class ViewTests(TestCase):

    def test_dashboard_view(self):
        response = self.client.get(
            reverse("inventory:dashboard")
        )

        self.assertEqual(response.status_code, 200)

    def test_employees_view(self):
        response = self.client.get(
            reverse("inventory:employees")
        )

        self.assertEqual(response.status_code, 200)

    def test_assets_view(self):
        response = self.client.get(
            reverse("inventory:assets")
        )

        self.assertEqual(response.status_code, 200)