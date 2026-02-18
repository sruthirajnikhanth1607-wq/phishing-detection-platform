"""
URL Threat Analysis Module
Extracts and analyzes URLs for phishing indicators
"""

import re
from urllib.parse import urlparse
from typing import List, Dict
import socket

class URLThreatAnalyzer:
    def __init__(self):
        # Known legitimate domains
        self.trusted_domains = {
            'google.com', 'microsoft.com', 'apple.com', 'amazon.com',
            'facebook.com', 'twitter.com', 'linkedin.com', 'github.com'
        }
        
        # Common typosquatting patterns
        self.typosquat_patterns = {
            'paypal': ['paypa1', 'paypai', 'paypall', 'pay-pal'],
            'amazon': ['arnazon', 'amazom', 'amaz0n'],
            'google': ['goog1e', 'gooogle', 'g00gle'],
            'microsoft': ['micros0ft', 'mlcrosoft', 'microsfot'],
            'apple': ['app1e', 'appie', 'appl3'],
        }
        
        # Suspicious TLDs
        self.suspicious_tlds = [
            '.tk', '.ml', '.ga', '.cf', '.gq', '.xyz', '.top',
            '.loan', '.work', '.click', '.stream'
        ]
    
    def extract_urls(self, text: str) -> List[str]:
        """
        Extract all URLs from text
        """
        # Regex pattern for URLs
        url_pattern = r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
        urls = re.findall(url_pattern, text)
        
        # Also find URLs without protocol
        no_protocol_pattern = r'(?:www\.)?[a-zA-Z0-9-]+\.[a-zA-Z]{2,}(?:/[^\s]*)?'
        potential_urls = re.findall(no_protocol_pattern, text)
        
        # Filter out already found URLs and add new ones
        for url in potential_urls:
            if url not in urls and not url.startswith('http'):
                urls.append('http://' + url)
        
        return urls
    
    def analyze_url(self, url: str) -> Dict:
        """
        Analyze a single URL for threat indicators
        """
        try:
            parsed = urlparse(url)
            domain = parsed.netloc.lower()
            path = parsed.path
            
            risk_score = 0
            risk_factors = []
            
            # Check 1: HTTP vs HTTPS
            if parsed.scheme == 'http':
                risk_score += 20
                risk_factors.append('Insecure HTTP connection')
            
            # Check 2: IP address instead of domain
            if self._is_ip_address(domain):
                risk_score += 30
                risk_factors.append('Uses IP address instead of domain name')
            
            # Check 3: Domain length (longer = more suspicious)
            if len(domain) > 30:
                risk_score += 15
                risk_factors.append('Unusually long domain name')
            
            # Check 4: Suspicious characters in domain
            suspicious_chars = ['-', '_', '..']
            if any(char in domain for char in suspicious_chars):
                if domain.count('-') > 2 or '..' in domain:
                    risk_score += 15
                    risk_factors.append('Suspicious characters in domain')
            
            # Check 5: Suspicious TLD
            for tld in self.suspicious_tlds:
                if domain.endswith(tld):
                    risk_score += 25
                    risk_factors.append(f'Suspicious TLD: {tld}')
                    break
            
            # Check 6: Typosquatting detection
            typosquat_result = self._check_typosquatting(domain)
            if typosquat_result:
                risk_score += 35
                risk_factors.append(f'Possible typosquatting: {typosquat_result}')
            
            # Check 7: Subdomain count (multiple subdomains can be suspicious)
            subdomain_count = domain.count('.')
            if subdomain_count > 3:
                risk_score += 10
                risk_factors.append('Multiple subdomains detected')
            
            # Check 8: Numeric characters in domain
            if sum(c.isdigit() for c in domain) > 3:
                risk_score += 10
                risk_factors.append('Excessive numbers in domain')
            
            # Check 9: URL shortener (common in phishing)
            shorteners = ['bit.ly', 'tinyurl.com', 'goo.gl', 't.co', 'ow.ly']
            if any(short in domain for short in shorteners):
                risk_score += 20
                risk_factors.append('URL shortener detected')
            
            # Check 10: Path length and complexity
            if len(path) > 50:
                risk_score += 10
                risk_factors.append('Unusually long URL path')
            
            # Cap risk score at 100
            risk_score = min(risk_score, 100)
            
            # Determine risk level
            if risk_score >= 70:
                risk_level = 'High'
            elif risk_score >= 40:
                risk_level = 'Medium'
            else:
                risk_level = 'Low'
            
            return {
                'url': url,
                'domain': domain,
                'is_https': parsed.scheme == 'https',
                'risk_score': risk_score,
                'risk_level': risk_level,
                'risk_factors': risk_factors,
                'domain_length': len(domain),
                'subdomain_count': subdomain_count
            }
            
        except Exception as e:
            return {
                'url': url,
                'error': str(e),
                'risk_level': 'Unknown'
            }
    
    def _is_ip_address(self, domain: str) -> bool:
        """
        Check if domain is an IP address
        """
        # Remove port if present
        domain = domain.split(':')[0]
        
        # Check IPv4
        ipv4_pattern = r'^(\d{1,3}\.){3}\d{1,3}$'
        if re.match(ipv4_pattern, domain):
            return True
        
        # Check IPv6 (simplified)
        if ':' in domain and '[' not in domain:
            return True
        
        return False
    
    def _check_typosquatting(self, domain: str) -> str:
        """
        Check for common typosquatting patterns
        """
        for legitimate, variants in self.typosquat_patterns.items():
            for variant in variants:
                if variant in domain:
                    return f'Similar to {legitimate}.com'
        
        # Check for character substitutions
        substitutions = {
            '0': 'o',
            '1': 'l', 
            '3': 'e',
            '5': 's',
            '8': 'b'
        }
        
        for brand in self.typosquat_patterns.keys():
            if self._fuzzy_match(domain, brand, substitutions):
                return f'Possible misspelling of {brand}.com'
        
        return None
    
    def _fuzzy_match(self, domain: str, brand: str, substitutions: dict) -> bool:
        """
        Check if domain is a fuzzy match for a brand
        """
        if brand not in domain:
            return False
        
        for orig, replacement in substitutions.items():
            if orig in domain and brand.replace(replacement, orig) in domain:
                return True
        
        return False
    
    def analyze_all_urls(self, text: str) -> List[Dict]:
        """
        Extract and analyze all URLs in text
        """
        urls = self.extract_urls(text)
        results = []
        
        for url in urls:
            analysis = self.analyze_url(url)
            results.append(analysis)
        
        return results


if __name__ == '__main__':
    # Test the URL analyzer
    analyzer = URLThreatAnalyzer()
    
    test_text = """
    Click here to verify your account: http://paypa1-secure.com/verify
    Or visit our official site: https://example.com
    """
    
    print("Testing URL Threat Analyzer")
    print("=" * 60)
    
    results = analyzer.analyze_all_urls(test_text)
    
    for result in results:
        print(f"\nURL: {result['url']}")
        print(f"Domain: {result.get('domain', 'N/A')}")
        print(f"Risk Level: {result['risk_level']}")
        print(f"Risk Score: {result.get('risk_score', 0)}/100")
        print(f"HTTPS: {result.get('is_https', False)}")
        if result.get('risk_factors'):
            print("Risk Factors:")
            for factor in result['risk_factors']:
                print(f"  - {factor}")
