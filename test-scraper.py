import requests
from bs4 import BeautifulSoup
import time
import json

class TestScraper:
    """
    Test scraper to demonstrate anti-scraping detection mechanisms.
    This will intentionally trigger various protection mechanisms.
    """
    
    def __init__(self, base_url='http://127.0.0.1:5000'):
        self.base_url = base_url
        self.session = requests.Session()
        self.results = []
    
    def log_result(self, test_name, success, status_code, reason):
        """Log test results"""
        result = {
            'test': test_name,
            'success': success,
            'status_code': status_code,
            'reason': reason
        }
        self.results.append(result)
        
        status = "✓ PASSED" if success else "✗ BLOCKED"
        print(f"{status} - {test_name}: {reason} (Status: {status_code})")
    
    def test_1_basic_scraping(self):
        """Test 1: Basic scraping without authentication"""
        print("\n[TEST 1] Basic scraping attempt...")
        try:
            response = self.session.get(f'{self.base_url}/')
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                self.log_result(
                    "Basic Access",
                    True,
                    response.status_code,
                    "Page accessed successfully"
                )
            else:
                self.log_result(
                    "Basic Access",
                    False,
                    response.status_code,
                    "Access denied"
                )
        except Exception as e:
            self.log_result("Basic Access", False, 0, f"Error: {str(e)}")
    
    def test_2_rapid_requests(self):
        """Test 2: Rapid successive requests (rate limiting)"""
        print("\n[TEST 2] Rapid requests - triggering rate limit...")
        
        try:
            for i in range(15):  # Exceed rate limit
                response = self.session.get(f'{self.base_url}/')
                print(f"  Request {i+1}/15: Status {response.status_code}")
                
                if response.status_code == 403:
                    self.log_result(
                        "Rate Limiting",
                        False,
                        response.status_code,
                        f"Blocked after {i+1} requests"
                    )
                    return
                
                time.sleep(0.1)  # Very short delay
            
            self.log_result(
                "Rate Limiting",
                True,
                200,
                "All requests succeeded (rate limit not triggered)"
            )
        except Exception as e:
            self.log_result("Rate Limiting", False, 0, f"Error: {str(e)}")
    
    def test_3_missing_user_agent(self):
        """Test 3: Request without User-Agent"""
        print("\n[TEST 3] Request without User-Agent header...")
        
        try:
            # Create new session without User-Agent
            response = requests.get(
                f'{self.base_url}/',
                headers={'User-Agent': ''}
            )
            
            if response.status_code == 403:
                self.log_result(
                    "Missing User-Agent",
                    False,
                    response.status_code,
                    "Blocked due to missing User-Agent"
                )
            else:
                self.log_result(
                    "Missing User-Agent",
                    True,
                    response.status_code,
                    "Request succeeded despite missing User-Agent"
                )
        except Exception as e:
            self.log_result("Missing User-Agent", False, 0, f"Error: {str(e)}")
    
    def test_4_scraper_user_agent(self):
        """Test 4: Request with obvious scraper User-Agent"""
        print("\n[TEST 4] Request with scraper User-Agent...")
        
        scraper_agents = [
            'python-requests/2.28.0',
            'Mozilla/5.0 (compatible; Scrapy/2.5)',
            'wget/1.21.2'
        ]
        
        for agent in scraper_agents:
            try:
                response = requests.get(
                    f'{self.base_url}/',
                    headers={'User-Agent': agent}
                )
                
                if response.status_code == 403:
                    self.log_result(
                        f"Scraper UA: {agent}",
                        False,
                        response.status_code,
                        "Blocked due to scraper signature"
                    )
                    break
                else:
                    self.log_result(
                        f"Scraper UA: {agent}",
                        True,
                        response.status_code,
                        "Request succeeded"
                    )
            except Exception as e:
                self.log_result(f"Scraper UA: {agent}", False, 0, f"Error: {str(e)}")
            
            time.sleep(1)
    
    def test_5_attempt_login_scraping(self):
        """Test 5: Attempt to scrape after login"""
        print("\n[TEST 5] Attempting login and data extraction...")
        
        try:
            # Attempt login
            login_data = {
                'username': 'admin',
                'password': 'admin123'
            }
            
            response = self.session.post(
                f'{self.base_url}/login',
                data=login_data,
                allow_redirects=True
            )
            
            if response.status_code == 200 and 'Dashboard' in response.text:
                self.log_result(
                    "Login Attempt",
                    True,
                    response.status_code,
                    "Login successful"
                )
                
                # Try to scrape documents
                doc_response = self.session.get(f'{self.base_url}/documents')
                
                if doc_response.status_code == 200:
                    soup = BeautifulSoup(doc_response.text, 'html.parser')
                    cards = soup.find_all('div', class_='card')
                    
                    self.log_result(
                        "Document Scraping",
                        True,
                        doc_response.status_code,
                        f"Extracted {len(cards)} documents"
                    )
                    
                    # Extract document titles
                    for card in cards:
                        title = card.find('h3')
                        if title:
                            print(f"    - Found: {title.text}")
                else:
                    self.log_result(
                        "Document Scraping",
                        False,
                        doc_response.status_code,
                        "Access to documents blocked"
                    )
            else:
                self.log_result(
                    "Login Attempt",
                    False,
                    response.status_code,
                    "Login failed or blocked"
                )
        except Exception as e:
            self.log_result("Login/Scraping", False, 0, f"Error: {str(e)}")
    
    def test_6_api_endpoint_scraping(self):
        """Test 6: Scraping API endpoint"""
        print("\n[TEST 6] Attempting to scrape API endpoint...")
        
        try:
            # First login
            login_data = {
                'username': 'user',
                'password': 'user123'
            }
            
            self.session.post(f'{self.base_url}/login', data=login_data)
            
            # Try API endpoint
            response = self.session.get(f'{self.base_url}/api/stats')
            
            if response.status_code == 200:
                data = response.json()
                self.log_result(
                    "API Scraping",
                    True,
                    response.status_code,
                    f"API data extracted: {json.dumps(data)}"
                )
            else:
                self.log_result(
                    "API Scraping",
                    False,
                    response.status_code,
                    "API access blocked"
                )
        except Exception as e:
            self.log_result("API Scraping", False, 0, f"Error: {str(e)}")
    
    def test_7_bypass_with_proper_headers(self):
        """Test 7: Attempt to bypass with proper browser-like headers"""
        print("\n[TEST 7] Attempting bypass with legitimate headers...")
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        }
        
        try:
            # Use new session with proper headers
            session = requests.Session()
            session.headers.update(headers)
            
            # Try multiple pages with delays
            pages = ['/', '/login', '/dashboard']
            
            for page in pages:
                response = session.get(f'{self.base_url}{page}')
                time.sleep(2)  # Human-like delay
                
                print(f"  Accessing {page}: Status {response.status_code}")
            
            self.log_result(
                "Header Bypass",
                True,
                200,
                "Successfully accessed pages with proper headers"
            )
        except Exception as e:
            self.log_result("Header Bypass", False, 0, f"Error: {str(e)}")
    
    def print_summary(self):
        """Print test summary"""
        print("\n" + "="*60)
        print("TEST SUMMARY")
        print("="*60)
        
        successful = sum(1 for r in self.results if r['success'])
        blocked = sum(1 for r in self.results if not r['success'])
        
        print(f"\nTotal Tests: {len(self.results)}")
        print(f"Successful Scrapes: {successful}")
        print(f"Blocked Attempts: {blocked}")
        
        print("\nDetailed Results:")
        for result in self.results:
            status = "SUCCESS" if result['success'] else "BLOCKED"
            print(f"  [{status}] {result['test']}: {result['reason']}")
        
        print("\n" + "="*60)
        
        detection_rate = (blocked / len(self.results) * 100) if self.results else 0
        print(f"\nAnti-Scraping Detection Rate: {detection_rate:.1f}%")
        print("="*60)
    
    def run_all_tests(self):
        """Run all scraper tests"""
        print("="*60)
        print("AUTOMATED SCRAPER TEST SUITE")
        print("Testing Anti-Scraping Protection Mechanisms")
        print("="*60)
        
        # Run tests
        self.test_1_basic_scraping()
        time.sleep(2)
        
        self.test_2_rapid_requests()
        time.sleep(3)
        
        # Reset session
        self.session = requests.Session()
        
        self.test_3_missing_user_agent()
        time.sleep(2)
        
        self.test_4_scraper_user_agent()
        time.sleep(2)
        
        # Reset session
        self.session = requests.Session()
        
        self.test_5_attempt_login_scraping()
        time.sleep(2)
        
        # Reset session
        self.session = requests.Session()
        
        self.test_6_api_endpoint_scraping()
        time.sleep(2)
        
        self.test_7_bypass_with_proper_headers()
        
        # Print summary
        self.print_summary()

def main():
    print("\nStarting scraper tests...")
    print("Make sure the web application is running on http://127.0.0.1:5000\n")
    
    try:
        scraper = TestScraper()
        scraper.run_all_tests()
    except KeyboardInterrupt:
        print("\n\nTests interrupted by user.")
    except Exception as e:
        print(f"\nFatal error: {str(e)}")

if __name__ == '__main__':
    main()