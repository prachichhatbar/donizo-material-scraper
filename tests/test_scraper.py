import unittest
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scraper import DonizoScraper
from unittest.mock import patch, MagicMock
import json

class TestDonizoScraper(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures"""
        self.scraper = DonizoScraper()
    
    def test_config_loading(self):
        """Test that configuration loads correctly"""
        self.assertIsNotNone(self.scraper.config)
        self.assertIn('suppliers', self.scraper.config)
        self.assertIn('scraper_settings', self.scraper.config)
    
    def test_price_extraction(self):
        """Test price extraction from various formats"""
        test_cases = [
            ("25,99 €", {"value": 25.99, "currency": "EUR"}),
            ("1 234,50 €", {"value": 1234.50, "currency": "EUR"}),
            ("15€", {"value": 15.0, "currency": "EUR"}),
            ("invalid price", None)
        ]
        
        for price_text, expected in test_cases:
            result = self.scraper.extract_price(price_text)
            if expected is None:
                self.assertIsNone(result)
            else:
                self.assertEqual(result["value"], expected["value"])
                self.assertEqual(result["currency"], expected["currency"])
    
    def test_product_id_generation(self):
        """Test product ID generation from URLs"""
        test_urls = [
            "https://www.leroymerlin.fr/products/carrelage-sol-123",
            "https://www.castorama.fr/toilets/wc-456"
        ]
        
        for url in test_urls:
            product_id = self.scraper.generate_product_id(url)
            self.assertIsInstance(product_id, str)
            self.assertGreater(len(product_id), 0)
    
    def test_headers_generation(self):
        """Test that random headers are generated"""
        headers1 = self.scraper.get_random_headers()
        headers2 = self.scraper.get_random_headers()
        
        self.assertIn('User-Agent', headers1)
        self.assertIn('Accept-Language', headers1)
        # Headers might be different due to randomization
        self.assertIsInstance(headers1['User-Agent'], str)
    
    def test_summary_stats(self):
        """Test summary statistics generation"""
        # Mock some data
        self.scraper.scraped_data = [
            {
                "supplier": "leroymerlin",
                "category": "tiles", 
                "price": {"value": 25.99, "currency": "EUR"}
            },
            {
                "supplier": "leroymerlin",
                "category": "toilets",
                "price": {"value": 150.0, "currency": "EUR"}
            }
        ]
        
        stats = self.scraper.get_summary_stats()
        
        self.assertEqual(stats["total_products"], 2)
        self.assertEqual(stats["by_supplier"]["leroymerlin"], 2)
        self.assertEqual(stats["by_category"]["tiles"], 1)
        self.assertEqual(stats["by_category"]["toilets"], 1)
        self.assertIn("price_range", stats)

if __name__ == "__main__":
    unittest.main()