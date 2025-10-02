from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import asyncio
import aiohttp
from parser import ProductParser
from excel_export import ExcelExporter
import os
import uuid
from datetime import datetime
import logging

app = Flask(__name__)
CORS(app)
logging.basicConfig(level=logging.INFO)


@app.route('/api/parse', methods=['POST'])
async def parse_products():
    try:
        data = request.json
        product_name = data.get('product_name')
        website = data.get('website', 'wildberries.ru')

        if not product_name:
            return jsonify({'error': 'Product name is required'}), 400

        # Generate unique task ID
        task_id = str(uuid.uuid4())

        # Start parsing
        parser = ProductParser()
        start_time = datetime.now()

        products = await parser.parse_products(product_name, website)

        end_time = datetime.now()

        if not products:
            return jsonify({'error': 'No products found'}), 404

        # Export to Excel
        exporter = ExcelExporter()
        filename = exporter.export_to_excel(products, product_name)

        # Calculate statistics
        prices = [p['price'] for p in products if p['price']]
        stats = {
            'task_id': task_id,
            'start_time': start_time.isoformat(),
            'end_time': end_time.isoformat(),
            'products_count': len(products),
            'min_price': min(prices) if prices else 0,
            'max_price': max(prices) if prices else 0,
            'avg_price': sum(prices) / len(prices) if prices else 0,
            'filename': filename
        }

        return jsonify(stats)

    except Exception as e:
        logging.error(f"Error during parsing: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/download/<filename>')
def download_file(filename):
    try:
        return send_file(f'exports/{filename}', as_attachment=True)
    except Exception as e:
        return jsonify({'error': str(e)}), 404


if __name__ == '__main__':
    # Create exports directory if not exists
    os.makedirs('exports', exist_ok=True)
    app.run(debug=True, port=5000)