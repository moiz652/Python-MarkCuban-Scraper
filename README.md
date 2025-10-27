# Python Scraper for Mark Cuban Companies Website

This Python script scrapes company details from the `https://markcubancompanies.com/` website. It extracts the **Brand Name**, **Brand Website**, **Facebook Link**, and **Instagram Link** for each company listed.

## How It Works

The script performs a two-step process:

1.  **Main Page Scraping:** It first fetches the main companies page using the `requests` library with appropriate headers to mimic a browser. It parses the HTML using `BeautifulSoup` to find all company listings (identified by `<article class="company-item">`). For each company, it extracts the brand name (`<p class="title">`) and the URL (`<a class="pos-abs-cover">`) that likely opens the company's detail pop-up/modal.
2.  **Detail Page Scraping:** The script then iterates through the list of collected detail URLs. For each URL, it sends another request (with a short delay) to fetch the HTML content of that specific company's detail view. It parses this second HTML page, specifically looking for the section (`<div class="col right">`) containing the website and social links, and extracts the `href` values for the official website, Facebook, and Instagram.
3.  **Data Aggregation & Export:** All extracted data is collected. If a specific link (website, Facebook, Instagram) isn't found in the expected structure on the detail page, "Not Found" is recorded. The complete dataset is then saved into a single structured CSV file named `mark_cuban_companies_detailed.csv`. Error handling is included for network issues (like timeouts or HTTP errors) during both stages.

## Technologies Used

* **Python 3**
* **Requests:** For making HTTP requests to fetch webpage content.
* **BeautifulSoup (bs4):** For parsing the HTML structure of both the main page and the detail pages.
* **CSV:** Python's built-in module for writing the scraped data to a CSV file.
* **time:** For adding delays between requests to be polite to the server.
* **urllib.parse:** For constructing absolute URLs from potential relative links found on the page.

## How to Use

1.  Ensure you have Python 3 installed.
2.  Install the required libraries:
    ```bash
    pip install requests beautifulsoup4
    ```
3.  Save the script as a Python file (e.g., `mark_cuban_scraper.py`).
4.  Run the script from your terminal:
    ```bash
    python mark_cuban_scraper.py
    ```
5.  The script will print its progress, indicating the main page fetch and then the scraping progress for each company's details.
6.  Upon completion, a CSV file named `mark_cuban_companies_detailed.csv` will be created in the same directory containing the scraped data.

## Requirements

* Python 3.6+
* `requests` library
* `beautifulsoup4` library

## License

This project is licensed under the MIT License - see the LICENSE file for details.
