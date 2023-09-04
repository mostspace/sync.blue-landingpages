import requests
from bs4 import BeautifulSoup

def find_broken_links(url):
    # List to store broken links
    broken_links = []

    # Get content of the given URL
    response = requests.get(url)
    soup = BeautifulSoup(response.content, 'html.parser')

    # Extract all links
    links = [a['href'] for a in soup.find_all('a', href=True) if a['href'].startswith('http')]

    # List of common PHP error messages
    php_errors = [
        'Fatal error:',
        'Warning:',
        'Parse error:',
        'Notice:',
        'Deprecated:',
        'Strict Standards:',
        'Ohje',
        'Oops'
    ]

    # Check each link
    for link in links:
        try:
            print("Checking link: " + link)
            r = requests.get(link, timeout=10)
            #print(r.text)
            
            # Check if content has PHP errors
            if any(error in r.text for error in php_errors):
                print("Broken link found: " + link)
                broken_links.append(link)
        except requests.RequestException:
            pass

    return broken_links

# Test
url = "http://localhost:8000/de/apps/" #input("Enter the URL to check: ")
broken_links = find_broken_links(url)

if broken_links:
    print("Broken links found:")
    for link in broken_links:
        print(link)
else:
    print("No broken links found.")
