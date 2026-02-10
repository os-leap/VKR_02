import requests
from bs4 import BeautifulSoup
import os
import urllib.parse
from datetime import datetime

def scrape_edsoo_documents():
    """
    Scrape normative documents from https://edsoo.ru/normativnye-dokumenty/
    Download files and save document information.
    """
    
    # Create a directory for downloaded files
    download_dir = "edsoo_documents"
    os.makedirs(download_dir, exist_ok=True)
    
    # URL of the page to scrape
    url = "https://edsoo.ru/normativnye-dokumenty/"
    
    print(f"Fetching data from {url}...")
    
    try:
        # Get the page content
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        
        # Parse the HTML content
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Find document entries on the page
        # We need to analyze the structure of the page to find document elements
        print("Analyzing page structure...")
        
        # Look for possible containers that might hold document information
        # Common selectors for document lists
        document_containers = []
        
        # Try different common selectors for document listings
        selectors_to_try = [
            '.document-item', 
            '.norm-doc', 
            '.doc-list li',
            '.entry-content a[href$=".pdf"]',
            '.entry-content a[href$=".doc"]',
            '.entry-content a[href$=".docx"]',
            '.entry-content a[href$=".xls"]',
            '.entry-content a[href$=".xlsx"]',
            'article',
            '.post',
            '.page-content a',
            'a[href*="uploads"]',
            'a[href*="documents"]'
        ]
        
        found_documents = []
        
        for selector in selectors_to_try:
            elements = soup.select(selector)
            if elements:
                print(f"Found {len(elements)} elements with selector '{selector}'")
                
                for element in elements:
                    href = None
                    text = element.get_text(strip=True)
                    
                    # Look for links in the element
                    link = element.find('a') or element
                    
                    if link and link.get('href'):
                        href = link['href']
                    elif element.name == 'a' and element.get('href'):
                        href = element['href']
                    
                    if href and any(href.lower().endswith(ext) for ext in ['.pdf', '.doc', '.docx', '.xls', '.xlsx', '.txt', '.rtf']):
                        # Found a document link
                        doc_info = {
                            'title': text or link.get_text(strip=True),
                            'url': href,
                            'absolute_url': urllib.parse.urljoin(url, href)
                        }
                        
                        if doc_info not in found_documents:
                            found_documents.append(doc_info)
        
        # Also look for any links that appear to be documents anywhere in the content
        all_links = soup.find_all('a', href=True)
        for link in all_links:
            href = link['href']
            if any(href.lower().endswith(ext) for ext in ['.pdf', '.doc', '.docx', '.xls', '.xlsx', '.txt', '.rtf', '.zip']):
                doc_info = {
                    'title': link.get_text(strip=True) or href.split('/')[-1],
                    'url': href,
                    'absolute_url': urllib.parse.urljoin(url, href)
                }
                
                if doc_info not in found_documents:
                    found_documents.append(doc_info)
        
        print(f"\nFound {len(found_documents)} documents to download:")
        
        # Save document information to a file
        with open(os.path.join(download_dir, 'documents_info.txt'), 'w', encoding='utf-8') as info_file:
            info_file.write(f"Documents scraped from {url}\n")
            info_file.write(f"Scraped on: {datetime.now()}\n")
            info_file.write("-" * 50 + "\n\n")
            
            for i, doc in enumerate(found_documents, 1):
                print(f"{i}. Title: {doc['title']}")
                print(f"   URL: {doc['absolute_url']}")
                
                info_file.write(f"Document {i}:\n")
                info_file.write(f"Title: {doc['title']}\n")
                info_file.write(f"URL: {doc['absolute_url']}\n")
                info_file.write("-" * 30 + "\n")
                
                # Download the document
                try:
                    print(f"   Downloading...")
                    doc_response = requests.get(doc['absolute_url'], headers=headers, timeout=30)
                    doc_response.raise_for_status()
                    
                    # Get filename from URL or content-disposition header
                    filename = doc['url'].split('/')[-1]
                    if not any(filename.lower().endswith(ext) for ext in ['.pdf', '.doc', '.docx', '.xls', '.xlsx', '.txt', '.rtf', '.zip']):
                        # Try to get filename from Content-Disposition header
                        content_disposition = doc_response.headers.get('content-disposition')
                        if content_disposition and 'filename=' in content_disposition:
                            filename = content_disposition.split('filename=')[1].strip('"\'')
                        else:
                            # Default to generic name with proper extension
                            filename = f"document_{i}.{doc['absolute_url'].split('.')[-1]}"
                    
                    # Clean filename of problematic characters
                    filename = "".join(c for c in filename if c.isalnum() or c in (' ', '-', '_', '.',))
                    
                    filepath = os.path.join(download_dir, filename)
                    
                    # Handle duplicate filenames
                    counter = 1
                    original_filepath = filepath
                    while os.path.exists(filepath):
                        name, ext = os.path.splitext(original_filepath)
                        filepath = f"{name}_{counter}{ext}"
                        counter += 1
                    
                    with open(filepath, 'wb') as file:
                        file.write(doc_response.content)
                    
                    print(f"   Saved as: {filepath}")
                    info_file.write(f"Saved as: {filepath}\n\n")
                    
                except Exception as e:
                    error_msg = f"Error downloading {doc['absolute_url']}: {str(e)}"
                    print(f"   {error_msg}")
                    info_file.write(f"Download Error: {error_msg}\n\n")
        
        print(f"\nAll documents processed. Files saved in '{download_dir}' directory.")
        
    except requests.RequestException as e:
        print(f"Error fetching the webpage: {e}")
    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    scrape_edsoo_documents()