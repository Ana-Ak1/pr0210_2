import openpyxl
from openpyxl import Workbook
from openpyxl.drawing.image import Image
from openpyxl.styles import Font, Alignment
import requests
import os
from datetime import datetime
import io


class ExcelExporter:
    def __init__(self):
        self.exports_dir = 'exports'
        os.makedirs(self.exports_dir, exist_ok=True)

    def export_to_excel(self, products, product_name):
        """Export products to Excel with images"""
        wb = Workbook()
        ws = wb.active
        ws.title = "Products"

        # Headers
        headers = ['Название', 'Цена', 'Артикул', 'Рейтинг', 'Отзывы', 'Ссылка', 'Изображение']
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = Font(bold=True)
            cell.alignment = Alignment(horizontal='center')

        # Data
        for row, product in enumerate(products, 2):
            ws.cell(row=row, column=1, value=product['name'])
            ws.cell(row=row, column=2, value=product['price'])
            ws.cell(row=row, column=3, value=product['article'])
            ws.cell(row=row, column=4, value=product['rating'])
            ws.cell(row=row, column=5, value=product['reviews_count'])
            ws.cell(row=row, column=6, value=product['link'])

            # Add image if available
            if product['image_url']:
                try:
                    self.add_image_to_cell(ws, product['image_url'], row, 7)
                except Exception as e:
                    print(f"Error adding image: {e}")

        # Adjust column widths
        ws.column_dimensions['A'].width = 40
        ws.column_dimensions['B'].width = 15
        ws.column_dimensions['C'].width = 15
        ws.column_dimensions['D'].width = 10
        ws.column_dimensions['E'].width = 10
        ws.column_dimensions['F'].width = 50
        ws.column_dimensions['G'].width = 20

        # Save file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"парсинг_{product_name}_{timestamp}.xlsx"
        filepath = os.path.join(self.exports_dir, filename)
        wb.save(filepath)

        return filename

    def add_image_to_cell(self, worksheet, image_url, row, column):
        """Download and add image to Excel cell"""
        try:
            response = requests.get(image_url, timeout=10)
            if response.status_code == 200:
                image_data = io.BytesIO(response.content)
                img = Image(image_data)

                # Resize image
                img.width = 80
                img.height = 80

                # Position image in cell
                cell_ref = worksheet.cell(row=row, column=column).coordinate
                worksheet.add_image(img, cell_ref)

        except Exception as e:
            print(f"Error processing image {image_url}: {e}")