import asyncio
import aiohttp
from bs4 import BeautifulSoup
from fake_useragent import UserAgent
import logging
from urllib.parse import urljoin, quote
import re


class ProductParser:
    def __init__(self):
        self.ua = UserAgent()
        self.session = None

    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()

    async def parse_products(self, product_name, website):
        headers = {
            'User-Agent': self.ua.random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'ru-RU,ru;q=0.8,en-US;q=0.5,en;q=0.3',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
        }

        async with aiohttp.ClientSession(headers=headers) as session:
            if 'wildberries.ru' in website:
                return await self.parse_wildberries(session, product_name)
            elif 'ozon.ru' in website:
                return await self.parse_ozon(session, product_name)
            else:
                # Generic parser for other sites
                return await self.parse_generic(session, product_name, website)

    async def parse_wildberries(self, session, product_name):
        """Parser for Wildberries"""
        try:
            search_url = f"https://www.wildberries.ru/catalog/0/search.aspx?search={quote(product_name)}"

            async with session.get(search_url) as response:
                if response.status != 200:
                    return []

                html = await response.text()
                soup = BeautifulSoup(html, 'lxml')

                products = []
                product_cards = soup.find_all('div', {'class': re.compile(r'product-card')})

                for card in product_cards[:20]:  # Limit to 20 products
                    try:
                        product = self.extract_wildberries_product(card)
                        if product:
                            products.append(product)
                    except Exception as e:
                        logging.error(f"Error extracting product: {e}")
                        continue

                return products

        except Exception as e:
            logging.error(f"Error parsing Wildberries: {e}")
            return []

    def extract_wildberries_product(self, card):
        """Extract product data from Wildberries card"""
        try:
            # Name
            name_elem = card.find('span', {'class': re.compile(r'product-name')})
            name = name_elem.get_text(strip=True) if name_elem else 'N/A'

            # Price
            price_elem = card.find('ins', {'class': re.compile(r'price')}) or card.find('span',
                                                                                        {'class': re.compile(r'price')})
            price_text = price_elem.get_text(strip=True) if price_elem else ''
            price = self.clean_price(price_text)

            # Article/SKU
            article = card.get('data-nm-id', 'N/A')

            # Rating
            rating_elem = card.find('span', {'class': re.compile(r'rating')})
            rating = float(rating_elem.get_text(strip=True)) if rating_elem else 0

            # Reviews count
            reviews_elem = card.find('span', {'class': re.compile(r'reviews')})
            reviews_text = reviews_elem.get_text(strip=True) if reviews_elem else '0'
            reviews_count = self.clean_reviews_count(reviews_text)

            # Link
            link_elem = card.find('a', href=True)
            link = urljoin('https://www.wildberries.ru', link_elem['href']) if link_elem else ''

            # Image
            img_elem = card.find('img')
            image_url = img_elem.get('src') if img_elem else ''
            if image_url and not image_url.startswith('http'):
                image_url = urljoin('https://', image_url)

            return {
                'name': name,
                'price': price,
                'article': article,
                'rating': rating,
                'reviews_count': reviews_count,
                'link': link,
                'image_url': image_url
            }

        except Exception as e:
            logging.error(f"Error extracting Wildberries product: {e}")
            return None

    async def parse_ozon(self, session, product_name):
        """Parser for Ozon (placeholder implementation)"""
        # Similar implementation for Ozon
        return []

    async def parse_generic(self, session, product_name, website):
        """Generic parser for other websites"""
        return []

    def clean_price(self, price_text):
        """Clean and convert price text to float"""
        try:
            cleaned = re.sub(r'[^\d,]', '', price_text)
            cleaned = cleaned.replace(',', '.')
            return float(cleaned) if cleaned else 0
        except:
            return 0

    def clean_reviews_count(self, reviews_text):
        """Clean reviews count text to integer"""
        try:
            return int(re.sub(r'[^\d]', '', reviews_text))
        except:
            return 0