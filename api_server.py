from flask import Flask, jsonify, request
import json
import os
from datetime import datetime
from typing import Dict, List, Optional

app = Flask(__name__)

class MaterialsAPI:
    def __init__(self, data_file="data/materials.json"):
        self.data_file = data_file
        self.materials = self.load_materials()
    
    def load_materials(self) -> List[Dict]:
        """Load materials from JSON file"""
        try:
            if os.path.exists(self.data_file):
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            print(f"Error loading materials: {e}")
        return []
    
    def filter_materials(self, category: Optional[str] = None, 
                        supplier: Optional[str] = None,
                        min_price: Optional[float] = None,
                        max_price: Optional[float] = None,
                        limit: Optional[int] = None) -> List[Dict]:
        """Filter materials based on parameters"""
        filtered = self.materials.copy()
        
        if category:
            filtered = [m for m in filtered if m.get('category', '').lower() == category.lower()]
        
        if supplier:
            filtered = [m for m in filtered if m.get('supplier', '').lower() == supplier.lower()]
        
        if min_price is not None:
            filtered = [m for m in filtered if m.get('price', {}).get('value', 0) >= min_price]
        
        if max_price is not None:
            filtered = [m for m in filtered if m.get('price', {}).get('value', 0) <= max_price]
        
        if limit:
            filtered = filtered[:limit]
        
        return filtered

api = MaterialsAPI()

@app.route('/materials', methods=['GET'])
def get_all_materials():
    """Get all materials with optional filters"""
    category = request.args.get('category')
    supplier = request.args.get('supplier')
    min_price = request.args.get('min_price', type=float)
    max_price = request.args.get('max_price', type=float)
    limit = request.args.get('limit', type=int, default=100)
    
    materials = api.filter_materials(category, supplier, min_price, max_price, limit)
    
    return jsonify({
        "status": "success",
        "count": len(materials),
        "materials": materials,
        "timestamp": datetime.now().isoformat()
    })

@app.route('/materials/<category>', methods=['GET'])
def get_materials_by_category(category):
    """Get materials by category"""
    materials = api.filter_materials(category=category)
    
    return jsonify({
        "status": "success",
        "category": category,
        "count": len(materials),
        "materials": materials,
        "timestamp": datetime.now().isoformat()
    })

@app.route('/materials/suppliers/<supplier>', methods=['GET'])
def get_materials_by_supplier(supplier):
    """Get materials by supplier"""
    materials = api.filter_materials(supplier=supplier)
    
    return jsonify({
        "status": "success", 
        "supplier": supplier,
        "count": len(materials),
        "materials": materials,
        "timestamp": datetime.now().isoformat()
    })

@app.route('/stats', methods=['GET'])
def get_stats():
    """Get summary statistics"""
    materials = api.materials
    
    stats = {
        "total_products": len(materials),
        "suppliers": {},
        "categories": {},
        "price_stats": {}
    }
    
    # Count by supplier and category
    for material in materials:
        supplier = material.get('supplier', 'unknown')
        category = material.get('category', 'unknown')
        
        stats['suppliers'][supplier] = stats['suppliers'].get(supplier, 0) + 1
        stats['categories'][category] = stats['categories'].get(category, 0) + 1
    
    # Price statistics
    prices = [m['price']['value'] for m in materials if m.get('price')]
    if prices:
        stats['price_stats'] = {
            "min": min(prices),
            "max": max(prices),
            "average": sum(prices) / len(prices),
            "count": len(prices)
        }
    
    return jsonify({
        "status": "success",
        "stats": stats,
        "timestamp": datetime.now().isoformat()
    })

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "Donizo Materials API",
        "timestamp": datetime.now().isoformat(),
        "data_file_exists": os.path.exists(api.data_file),
        "total_materials": len(api.materials)
    })

if __name__ == '__main__':
    print("🚀 Starting Donizo Materials API Server")
    print("Available endpoints:")
    print("  GET /materials - All materials with filters")
    print("  GET /materials/<category> - Materials by category")
    print("  GET /materials/suppliers/<supplier> - Materials by supplier")
    print("  GET /stats - Summary statistics")
    print("  GET /health - Health check")
    print("\nExample: http://localhost:5001/materials/tiles")
    
    app.run(debug=True, host='0.0.0.0', port=5001)