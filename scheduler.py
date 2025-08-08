import schedule
import time
import json
from datetime import datetime, timezone
from scraper import DonizoScraper
from vector_db_adapter import VectorDBAdapter
import logging

class AutoSyncScheduler:
    """Automated scraping and data synchronization"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.scraper = DonizoScraper()
        self.vector_adapter = VectorDBAdapter()
    
    def run_full_sync(self):
        """Run complete scraping and data processing pipeline"""
        try:
            self.logger.info("🚀 Starting automated sync")
            
            # Scrape fresh data
            products = self.scraper.scrape_all()
            
            if not products:
                self.logger.warning("No products scraped, skipping sync")
                return
            
            # Save in multiple formats
            self.scraper.save_to_json()
            self.scraper.save_to_csv()
            
            # Prepare for vector DB
            self.vector_adapter.save_vector_format(products)
            
            # Generate sync report
            self.generate_sync_report(products)
            
            self.logger.info(f"✅ Sync completed: {len(products)} products processed")
            
        except Exception as e:
            self.logger.error(f"❌ Sync failed: {e}")
    
    def generate_sync_report(self, products: List[Dict]):
        """Generate synchronization report"""
        report = {
            "sync_timestamp": datetime.now(timezone.utc).isoformat(),
            "total_products": len(products),
            "by_supplier": {},
            "by_category": {},
            "price_alerts": [],
            "new_products": [],
            "discontinued_products": []
        }
        
        # Count by supplier and category
        for product in products:
            supplier = product.get('supplier', 'unknown')
            category = product.get('category', 'unknown')
            
            report['by_supplier'][supplier] = report['by_supplier'].get(supplier, 0) + 1
            report['by_category'][category] = report['by_category'].get(category, 0) + 1
        
        # Save report
        with open(f"data/sync_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json", 'w') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        return report
    
    def start_scheduler(self):
        """Start the automated scheduler"""
        # Schedule different sync frequencies
        schedule.every().day.at("02:00").do(self.run_full_sync)  # Daily at 2 AM
        schedule.every().monday.at("01:00").do(self.run_full_sync)  # Weekly
        schedule.every().day.at("14:00").do(self.quick_price_check)  # Price checks
        
        print("📅 Scheduler started:")
        print("  - Full sync: Daily at 2:00 AM")
        print("  - Weekly sync: Mondays at 1:00 AM")
        print("  - Price checks: Daily at 2:00 PM")
        
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute
    
    def quick_price_check(self):
        """Quick price validation without full scrape"""
        self.logger.info("⚡ Running quick price check")
        # Implementation for spot price checking
        pass

if __name__ == "__main__":
    scheduler = AutoSyncScheduler()
    scheduler.start_scheduler()