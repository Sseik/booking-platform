from django.core.exceptions import ValidationError
from django.test import TestCase

from .models import Business


class BusinessTests(TestCase):
    def test_set_valid_time_zone(self):
        business = Business(name="Name", time_zone="Europe/Kyiv")
        business.full_clean()
        self.assertEqual(business.time_zone, "Europe/Kyiv")
    
    def test_set_invalid_time_zone(self):
        business = Business(name="Name", time_zone="Merry/Christmas")
        with self.assertRaises(ValidationError) as context:
            business.full_clean()
        self.assertIn("time_zone", context.exception.message_dict)
    
    def test_str(self):
        business = Business(name="Name", time_zone="Europe/Kyiv")
        self.assertEqual(str(business), "Name")
