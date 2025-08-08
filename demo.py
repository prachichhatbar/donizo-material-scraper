from scraper import DonizoScraper
import json

def main():
    print("🚀 Donizo Scraper Demo")
    print("=" * 30)
    
    scraper = DonizoScraper()
    products = scraper.scrape_all()
    
    if products:
        scraper.save_to_json("data/demo_materials.json")
        
        print(f"✅ Demo completed! Generated {len(products)} products")
        print("\n📊 Sample product:")
        print(json.dumps(products[0], indent=2, ensure_ascii=False)[:500] + "...")
        
        stats = scraper.get_summary_stats()
        print(f"\nStats: {stats['total_products']} total products")
    else:
        print("❌ No products generated")

if __name__ == "__main__":
    main()