import requests
from bs4 import BeautifulSoup
import csv
import time # Import time for adding delays
from urllib.parse import urljoin # To handle relative URLs

# Main page URL
main_url = 'https://markcubancompanies.com/'

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/108.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.9',
    'Accept-Language': 'en-US,en;q=0.9',
    'Connection': 'keep-alive',
    'Upgrade-Insecure-Requests': '1',
    'Sec-Fetch-Dest': 'document',
    'Sec-Fetch-Mode': 'navigate',
    'Sec-Fetch-Site': 'none',
    'Sec-Fetch-User': '?1',
    'Cache-Control': 'max-age=0',
}

all_company_data = []

try:
    # --- Step 1: Scrape the main page for company names and detail links ---
    print(f"Fetching main company list from {main_url}...")
    main_response = requests.get(main_url, headers=headers)
    main_response.raise_for_status()
    main_response.encoding = main_response.apparent_encoding or 'utf-8'
    main_html = main_response.text
    main_soup = BeautifulSoup(main_html, 'html.parser')

    # Find company containers
    company_articles = main_soup.find_all('article', class_='company-item')
    print(f"Found {len(company_articles)} potential companies.")

    # Extract name and detail URL for each
    company_details_to_scrape = []
    for article in company_articles:
        name = "Unknown Name"
        modal_url = None

        name_tag = article.find('p', class_='title')
        if name_tag:
            name = name_tag.get_text(strip=True)

        modal_link_tag = article.find('a', class_='pos-abs-cover', href=True) # Link that covers the article
        if modal_link_tag:
            relative_url = modal_link_tag['href']
            # Use urljoin to correctly combine base URL and relative path
            modal_url = urljoin(main_url, relative_url)

        if modal_url: # Only add if we found a link
            company_details_to_scrape.append({'name': name, 'url': modal_url})
        else:
             print(f"Warning: Could not find detail link for company: {name}")


    print(f"Identified {len(company_details_to_scrape)} companies with names and detail links.\n")

    # --- Step 2: Loop through each detail link and scrape the modal/detail content ---
    count = 0
    total = len(company_details_to_scrape)
    for company_info in company_details_to_scrape:
        count += 1
        detail_url = company_info['url']
        brand_name = company_info['name'] # Use name found on main page

        print(f"Scraping details for '{brand_name}' ({count}/{total})...") # Removed URL print for cleaner log

        # Initialize default values
        brand_website = "Not Found"
        facebook_link = "Not Found"
        instagram_link = "Not Found"

        try:
            # Add a small delay to be polite to the server
            time.sleep(0.3) # Wait 0.3 seconds between requests

            detail_response = requests.get(detail_url, headers=headers, timeout=10) # Added timeout
            detail_response.raise_for_status()
            detail_response.encoding = detail_response.apparent_encoding or 'utf-8'
            detail_html = detail_response.text
            detail_soup = BeautifulSoup(detail_html, 'html.parser')

            # --- Extract data from the detail/modal HTML ---
            # Find the right column containing the links (based on inspected HTML)
            right_col = detail_soup.find('div', class_='col right')

            if right_col:
                # Extract Website
                website_div = right_col.find('div', class_='websites')
                if website_div:
                    website_tag = website_div.find('a', href=True)
                    if website_tag:
                        brand_website = website_tag['href']

                # Extract Social Links
                social_div = right_col.find('div', class_='socials')
                if social_div:
                    social_links = social_div.find_all('a', href=True)
                    for link_tag in social_links:
                        href = link_tag['href']
                        platform = link_tag.get('data-platform', '').lower()

                        if 'facebook.com' in href or platform == 'facebook':
                            facebook_link = href
                        elif 'instagram.com' in href or platform == 'instagram':
                            instagram_link = href
                        # Could add elif for 'twitter.com' or platform == 'twitter' if needed
            else:
                # This case might happen if the modal content structure differs sometimes
                print(f"  - Warning: Could not find the expected 'col right' structure for {brand_name}. Links might be missing.")


        except requests.exceptions.Timeout:
             print(f"  - Error: Timeout occurred while fetching {detail_url}")
        except requests.exceptions.RequestException as e:
            # More specific error for 403 or other HTTP errors
            print(f"  - Error fetching detail URL {detail_url}: {e}")
        except Exception as e:
            # Catch other potential errors during parsing
            print(f"  - Error parsing details for {brand_name}: {e}")

        # Append the data found (or Not Found)
        all_company_data.append({
            'Brand Name': brand_name,
            'Brand Website': brand_website,
            'Facebook Link': facebook_link,
            'Instagram Link': instagram_link
        })

    # --- Step 3: Save the final results ---
    filename = 'mark_cuban_companies_detailed.csv'
    print(f"\nSaving detailed data to {filename}...")
    if all_company_data:
        try:
            # Define fieldnames explicitly based on what we collect
            fieldnames = ['Brand Name', 'Brand Website', 'Facebook Link', 'Instagram Link']
            keys = fieldnames # Use this order for the CSV header
            
            with open(filename, 'w', newline='', encoding='utf-8') as output_file:
                dict_writer = csv.DictWriter(output_file, fieldnames=keys)
                dict_writer.writeheader()
                dict_writer.writerows(all_company_data)
            print("Detailed data saved successfully!")
        except Exception as e:
            print(f"Error saving data to CSV: {e}")
    else:
        print("No detailed data was scraped.")


except requests.exceptions.RequestException as e:
    # Catch errors fetching the *main* page
    print(f"CRITICAL Error fetching the main URL {main_url}: {e}")
except Exception as e:
    # Catch any other initial errors
    print(f"An initial error occurred before detail scraping began: {e}")
