"""
Explainability Engine
Analyzes and explains why content is flagged as phishing
"""

import re
from typing import List, Dict, Tuple

class PhishingExplainer:
    def __init__(self):
        # Urgency indicators
        self.urgency_patterns = [
            r'\burgent\b', r'\bimmediate(?:ly)?\b', r'\bact now\b', r'\bquickly\b',
            r'\bexpir(?:e|es|ed|ing)\b', r'\blimited time\b', r'\bdeadline\b',
            r'\bhurry\b', r'\blast chance\b', r'\bfinal notice\b', r'\btoday only\b'
        ]
        
        # Credential/verification requests
        self.credential_patterns = [
            r'\bverif(?:y|ication)\b', r'\bconfirm\b', r'\bupdate\b',
            r'\bpassword\b', r'\busername\b', r'\blogin\b', r'\baccount\b',
            r'\bcredential(?:s)?\b', r'\bidentity\b', r'\bauthenticat(?:e|ion)\b'
        ]
        
        # Threat/fear language
        self.threat_patterns = [
            r'\bsuspend(?:ed)?\b', r'\bclos(?:e|ed|ing)\b', r'\bterminat(?:e|ed|ion)\b',
            r'\block(?:ed)?\b', r'\brestrict(?:ed)?\b', r'\bfreez(?:e|ing)\b',
            r'\bblock(?:ed)?\b', r'\bcancel(?:led)?\b', r'\bunusual activity\b',
            r'\bsecurity alert\b', r'\bwarning\b', r'\bunauthorized\b'
        ]
        
        # Financial/prize language
        self.financial_patterns = [
            r'\b(?:win|won)\b', r'\bprize\b', r'\bclaim\b', r'\brefund\b',
            r'\bmoney\b', r'\bcash\b', r'\bbank\b', r'\bcredit card\b',
            r'\bpayment\b', r'\binvoice\b', r'\btransfer\b', r'\$\d+',
            r'\bpaypal\b', r'\btax(?:es)?\b'
        ]
        
        # Generic suspicious patterns
        self.suspicious_patterns = [
            r'\bclick here\b', r'\bclick this link\b', r'\bclick below\b',
            r'\bresponse required\b', r'\baction required\b',
            r'\bcongratulations?\b', r'\byou(?:\'ve| have) won\b'
        ]
    
    def explain(self, text: str) -> Dict:
        """
        Analyze text and generate explanations for why it's suspicious
        """
        text_lower = text.lower()
        flags = []
        highlighted_spans = []
        recommendations = []
        
        # Check urgency language
        urgency_matches = self._find_pattern_matches(text, text_lower, self.urgency_patterns)
        if urgency_matches:
            flags.append("Contains urgency language to pressure quick action")
            highlighted_spans.extend(urgency_matches)
            recommendations.append("Be skeptical of messages creating artificial urgency")
        
        # Check credential requests
        credential_matches = self._find_pattern_matches(text, text_lower, self.credential_patterns)
        if credential_matches:
            flags.append("Requests personal credentials or verification")
            highlighted_spans.extend(credential_matches)
            recommendations.append("Never provide passwords or login credentials via email links")
        
        # Check threat language
        threat_matches = self._find_pattern_matches(text, text_lower, self.threat_patterns)
        if threat_matches:
            flags.append("Uses threatening language about account suspension")
            highlighted_spans.extend(threat_matches)
            recommendations.append("Legitimate companies don't threaten immediate account closure")
        
        # Check financial language
        financial_matches = self._find_pattern_matches(text, text_lower, self.financial_patterns)
        if financial_matches:
            flags.append("Contains financial or prize claims")
            highlighted_spans.extend(financial_matches)
            recommendations.append("Be cautious of unsolicited prize notifications or payment requests")
        
        # Check suspicious patterns
        suspicious_matches = self._find_pattern_matches(text, text_lower, self.suspicious_patterns)
        if suspicious_matches:
            flags.append("Uses manipulative call-to-action phrases")
            highlighted_spans.extend(suspicious_matches)
        
        # Check for multiple exclamation marks
        if text.count('!') >= 3:
            flags.append("Excessive use of exclamation marks (urgency tactic)")
        
        # Check for ALL CAPS sections
        caps_words = re.findall(r'\b[A-Z]{4,}\b', text)
        if caps_words:
            flags.append("Contains excessive capitalization (attention-grabbing tactic)")
            for word in caps_words[:3]:  # Limit to first 3
                highlighted_spans.append({
                    'text': word,
                    'start': text.find(word),
                    'end': text.find(word) + len(word),
                    'category': 'caps'
                })
        
        # Generic recommendations
        if flags:
            recommendations.extend([
                "Verify sender identity through official channels",
                "Do not click on links or download attachments",
                "Report suspicious emails to your IT department"
            ])
        
        # Remove duplicate recommendations
        recommendations = list(dict.fromkeys(recommendations))
        
        return {
            'flags': flags,
            'highlighted_spans': highlighted_spans,
            'recommendations': recommendations,
            'suspicious_phrase_count': len(highlighted_spans)
        }
    
    def _find_pattern_matches(self, original_text: str, lowercase_text: str, 
                             patterns: List[str]) -> List[Dict]:
        """
        Find all matches for given patterns and return span information
        """
        matches = []
        
        for pattern in patterns:
            for match in re.finditer(pattern, lowercase_text):
                start = match.start()
                end = match.end()
                
                # Get original case text
                matched_text = original_text[start:end]
                
                matches.append({
                    'text': matched_text,
                    'start': start,
                    'end': end,
                    'category': self._categorize_pattern(pattern)
                })
        
        return matches
    
    def _categorize_pattern(self, pattern: str) -> str:
        """
        Categorize pattern type for color coding
        """
        if pattern in self.urgency_patterns:
            return 'urgency'
        elif pattern in self.credential_patterns:
            return 'credential'
        elif pattern in self.threat_patterns:
            return 'threat'
        elif pattern in self.financial_patterns:
            return 'financial'
        else:
            return 'suspicious'
    
    def highlight_text(self, text: str, spans: List[Dict]) -> str:
        """
        Generate HTML with highlighted suspicious phrases
        """
        if not spans:
            return text
        
        # Sort spans by start position
        sorted_spans = sorted(spans, key=lambda x: x['start'])
        
        # Color mapping
        color_map = {
            'urgency': '#FFA500',      # Orange
            'credential': '#FF4444',   # Red
            'threat': '#FF0000',       # Bright Red
            'financial': '#FFD700',    # Gold
            'suspicious': '#FF69B4',   # Pink
            'caps': '#FFA500'          # Orange
        }
        
        result = []
        last_end = 0
        
        for span in sorted_spans:
            # Add text before this span
            result.append(text[last_end:span['start']])
            
            # Add highlighted span
            color = color_map.get(span['category'], '#FFFF00')
            result.append(
                f'<mark style="background-color: {color}; padding: 2px 4px; '
                f'border-radius: 3px; font-weight: 600;">{span["text"]}</mark>'
            )
            
            last_end = span['end']
        
        # Add remaining text
        result.append(text[last_end:])
        
        return ''.join(result)
    
    def generate_summary(self, text: str, is_phishing: bool, confidence: float) -> Dict:
        """
        Generate comprehensive explanation
        """
        explanation = self.explain(text)
        
        summary = {
            'classification': 'Phishing' if is_phishing else 'Legitimate',
            'confidence': confidence,
            'risk_score': int(confidence * 100),
            'flags': explanation['flags'],
            'recommendations': explanation['recommendations'],
            'highlighted_spans': explanation['highlighted_spans'],
            'suspicious_phrase_count': explanation['suspicious_phrase_count']
        }
        
        return summary


if __name__ == '__main__':
    # Test the explainer
    explainer = PhishingExplainer()
    
    test_text = """
    URGENT: Your account has been suspended due to unusual activity.
    
    You must verify your identity immediately by clicking the link below
    and confirming your password. Failure to act within 24 hours will
    result in permanent account closure.
    
    Click here to verify now: http://secure-verify.com
    
    Act immediately to restore access!
    """
    
    print("Testing Phishing Explainer")
    print("=" * 60)
    
    result = explainer.explain(test_text)
    
    print("\nDetected Flags:")
    for flag in result['flags']:
        print(f"  • {flag}")
    
    print(f"\nSuspicious Phrases Found: {result['suspicious_phrase_count']}")
    
    print("\nHighlighted Phrases:")
    for span in result['highlighted_spans'][:5]:  # Show first 5
        print(f"  • '{span['text']}' ({span['category']})")
    
    print("\nRecommendations:")
    for rec in result['recommendations']:
        print(f"  • {rec}")
    
    print("\n" + "=" * 60)
    print("HTML Output Preview:")
    print("=" * 60)
    html_output = explainer.highlight_text(test_text, result['highlighted_spans'])
    print(html_output[:200] + "...")
