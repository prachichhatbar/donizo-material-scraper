import json
import numpy as np
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Optional
import logging

class VectorDBAdapter:
    """Prepare scraped data for vector database ingestion"""
    
    def __init__(self, model_name="all-MiniLM-L6-v2"):
        """Initialize with sentence transformer model"""
        self.model = SentenceTransformer(model_name)
        self.logger = logging.getLogger(__name__)
        
    def create_text_representation(self, product: Dict) -> str:
        """Create searchable text representation of product"""
        parts = []
        
        if product.get('name'):
            parts.append(product['name'])
        if product.get('brand'):
            parts.append(f"Brand: {product['brand']}")
        if product.get('category'):
            parts.append(f"Category: {product['category']}")
        if product.get('measurement_unit'):
            parts.append(f"Unit: {product['measurement_unit']}")
        
        return " | ".join(parts)
    
    def generate_embedding(self, text: str) -> List[float]:
        """Generate vector embedding for text"""
        try:
            embedding = self.model.encode(text)
            return embedding.tolist()
        except Exception as e:
            self.logger.error(f"Error generating embedding: {e}")
            return []
    
    def prepare_for_vector_db(self, products: List[Dict]) -> List[Dict]:
        """Prepare products for vector database ingestion"""
        vector_ready_products = []
        
        for i, product in enumerate(products):
            if i % 50 == 0:
                self.logger.info(f"Processing product {i+1}/{len(products)}")
            
            # Create text representation
            text_repr = self.create_text_representation(product)
            
            # Generate embedding
            embedding = self.generate_embedding(text_repr)
            
            # Create vector DB record
            vector_product = {
                "id": product.get('id', f"product_{i}"),
                "text": text_repr,
                "embedding": embedding,
                "metadata": {
                    "name": product.get('name'),
                    "category": product.get('category'),
                    "supplier": product.get('supplier'),
                    "brand": product.get('brand'),
                    "price": product.get('price'),
                    "url": product.get('url'),
                    "image_url": product.get('image_url'),
                    "updated_at": product.get('updated_at'),
                    "availability": product.get('availability')
                }
            }
            
            vector_ready_products.append(vector_product)
        
        self.logger.info(f"Prepared {len(vector_ready_products)} products for vector DB")
        return vector_ready_products
    
    def save_vector_format(self, products: List[Dict], filename: str = "data/vector_materials.json"):
        """Save products in vector DB format"""
        try:
            vector_products = self.prepare_for_vector_db(products)
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(vector_products, f, indent=2, ensure_ascii=False)
            
            print(f"✅ Saved {len(vector_products)} products in vector format to {filename}")
        except Exception as e:
            self.logger.error(f"Error saving vector format: {e}")
    
    def find_similar_products(self, query: str, products: List[Dict], top_k: int = 5) -> List[Dict]:
        """Find similar products using vector similarity"""
        query_embedding = self.generate_embedding(query)
        
        if not query_embedding:
            return []
        
        similarities = []
        for product in products:
            if 'embedding' in product and product['embedding']:
                # Calculate cosine similarity
                prod_embedding = np.array(product['embedding'])
                query_vec = np.array(query_embedding)
                
                similarity = np.dot(prod_embedding, query_vec) / (
                    np.linalg.norm(prod_embedding) * np.linalg.norm(query_vec)
                )
                
                similarities.append({
                    "product": product,
                    "similarity": float(similarity)
                })
        
        # Sort by similarity and return top k
        similarities.sort(key=lambda x: x['similarity'], reverse=True)
        return [s['product'] for s in similarities[:top_k]]