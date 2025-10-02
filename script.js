class ProductParser {
    constructor() {
        this.apiBase = 'http://localhost:5000/api';
        this.init();
    }

    init() {
        document.getElementById('parseBtn').addEventListener('click', () => this.startParsing());
        document.getElementById('downloadBtn').addEventListener('click', () => this.downloadFile());
    }

    async startParsing() {
        const productName = document.getElementById('productName').value.trim();
        const website = document.getElementById('website').value;

        if (!productName) {
            this.showError('Введите название товара');
            return;
        }

        this.showLoading();
        this.hideError();
        this.hideResults();

        try {
            const response = await fetch(`${this.apiBase}/parse`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    product_name: productName,
                    website: website
                })
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || 'Произошла ошибка при парсинге');
            }

            this.displayResults(data);

        } catch (error) {
            this.showError(error.message);
        } finally {
            this.hideLoading();
        }
    }

    displayResults(data) {
        // Update statistics
        document.getElementById('productsCount').textContent = data.products_count;
        document.getElementById('minPrice').textContent = `${Math.round(data.min_price)} ₽`;
        document.getElementById('maxPrice').textContent = `${Math.round(data.max_price)} ₽`;
        document.getElementById('avgPrice').textContent = `${Math.round(data.avg_price)} ₽`;

        // Update time information
        const startTime = new Date(data.start_time);
        const endTime = new Date(data.end_time);
        const duration = (endTime - startTime) / 1000;

        document.getElementById('startTime').textContent = startTime.toLocaleString();
        document.getElementById('endTime').textContent = endTime.toLocaleString();
        document.getElementById('duration').textContent = `${duration.toFixed(2)} сек.`;

        // Store filename for download
        this.currentFilename = data.filename;

        // Create price distribution chart
        this.createPriceChart(data);

        // Show results section
        this.showResults();
    }

    createPriceChart(data) {
        const ctx = document.getElementById('priceChart').getContext('2d');

        // Destroy existing chart if it exists
        if (this.priceChart) {
            this.priceChart.destroy();
        }

        // Simple price distribution data
        const prices = [data.min_price, data.avg_price, data.max_price];

        this.priceChart = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: ['Минимальная', 'Средняя', 'Максимальная'],
                datasets: [{
                    label: 'Цены (руб)',
                    data: prices,
                    backgroundColor: [
                        '#4bc0c0',
                        '#36a2eb',
                        '#ff6384'
                    ],
                    borderColor: [
                        '#4bc0c0',
                        '#36a2eb',
                        '#ff6384'
                    ],
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: {
                        beginAtZero: true,
                        title: {
                            display: true,
                            text: 'Цена (руб)'
                        }
                    }
                },
                plugins: {
                    title: {
                        display: true,
                        text: 'Распределение цен'
                    }
                }
            }
        });
    }

    async downloadFile() {
        if (!this.currentFilename) {
            this.showError('Нет файла для скачивания');
            return;
        }

        try {
            const response = await fetch(`${this.apiBase}/download/${this.currentFilename}`);

            if (!response.ok) {
                throw new Error('Ошибка при скачивании файла');
            }

            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.style.display = 'none';
            a.href = url;
            a.download = this.currentFilename;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            document.body.removeChild(a);

        } catch (error) {
            this.showError(error.message);
        }
    }

    showLoading() {
        document.getElementById('loading').classList.remove('hidden');
    }

    hideLoading() {
        document.getElementById('loading').classList.add('hidden');
    }

    showResults() {
        document.getElementById('results').classList.remove('hidden');
    }

    hideResults() {
        document.getElementById('results').classList.add('hidden');
    }

    showError(message) {
        document.getElementById('errorMessage').textContent = message;
        document.getElementById('error').classList.remove('hidden');
    }

    hideError() {
        document.getElementById('error').classList.add('hidden');
    }
}

// Initialize the application when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new ProductParser();
});