"""
Phishing Detection Model Training Pipeline
Includes NLP preprocessing, feature engineering, and model training
"""

import pandas as pd
import numpy as np
import pickle
import re
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix, classification_report
import matplotlib.pyplot as plt
import seaborn as sns

class PhishingDetector:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(max_features=3000, ngram_range=(1, 2))
        self.model = None
        self.feature_names = None
        
    def preprocess_text(self, text):
        """
        NLP preprocessing pipeline
        """
        # Convert to lowercase
        text = text.lower()
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Tag URLs (preserve for feature extraction)
        text = re.sub(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', ' URL_TOKEN ', text)
        
        # Tag emails
        text = re.sub(r'\S+@\S+', ' EMAIL_TOKEN ', text)
        
        # Remove special characters but keep important punctuation
        text = re.sub(r'[^a-zA-Z0-9\s\.]', ' ', text)
        
        return text.strip()
    
    def extract_features(self, texts):
        """
        Feature engineering with urgency and threat indicators
        """
        features = []
        
        urgency_keywords = ['urgent', 'immediate', 'act now', 'verify', 'suspend', 'limited time', 
                           'expire', 'confirm', 'update', 'secure', 'alert', 'warning']
        
        credential_keywords = ['password', 'account', 'login', 'username', 'credential', 
                              'security', 'verify', 'confirm']
        
        financial_keywords = ['bank', 'credit card', 'paypal', 'payment', 'invoice', 
                             'refund', 'money', 'wire', 'transfer']
        
        for text in texts:
            text_lower = text.lower()
            
            # Count urgency indicators
            urgency_count = sum(1 for keyword in urgency_keywords if keyword in text_lower)
            
            # Count credential requests
            credential_count = sum(1 for keyword in credential_keywords if keyword in text_lower)
            
            # Count financial terms
            financial_count = sum(1 for keyword in financial_keywords if keyword in text_lower)
            
            # Count URLs
            url_count = text.count('URL_TOKEN')
            
            # Count exclamation marks (urgency indicator)
            exclamation_count = text.count('!')
            
            # Special character density
            special_chars = len(re.findall(r'[^a-zA-Z0-9\s]', text))
            
            features.append([
                urgency_count,
                credential_count,
                financial_count,
                url_count,
                exclamation_count,
                special_chars,
                len(text)  # Text length
            ])
        
        return np.array(features)
    
    def train(self, texts, labels):
        """
        Train multiple models and select best performer
        """
        # Preprocess texts
        processed_texts = [self.preprocess_text(text) for text in texts]
        
        # Extract TF-IDF features
        X_tfidf = self.vectorizer.fit_transform(processed_texts)
        self.feature_names = self.vectorizer.get_feature_names_out()
        
        # Extract additional features
        X_additional = self.extract_features(processed_texts)
        
        # Combine features
        from scipy.sparse import hstack
        X = hstack([X_tfidf, X_additional])
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, labels, test_size=0.2, random_state=42, stratify=labels
        )
        
        # Train multiple models
        models = {
            'Logistic Regression': LogisticRegression(max_iter=1000, random_state=42),
            'Random Forest': RandomForestClassifier(n_estimators=100, random_state=42),
            'Naive Bayes': MultinomialNB()
        }
        
        results = {}
        
        print("Training models...\n")
        
        for name, model in models.items():
            print(f"Training {name}...")
            model.fit(X_train, y_train)
            y_pred = model.predict(X_test)
            
            accuracy = accuracy_score(y_test, y_pred)
            precision = precision_score(y_test, y_pred, average='weighted')
            recall = recall_score(y_test, y_pred, average='weighted')
            f1 = f1_score(y_test, y_pred, average='weighted')
            
            results[name] = {
                'model': model,
                'accuracy': accuracy,
                'precision': precision,
                'recall': recall,
                'f1': f1,
                'predictions': y_pred
            }
            
            print(f"  Accuracy:  {accuracy:.4f}")
            print(f"  Precision: {precision:.4f}")
            print(f"  Recall:    {recall:.4f}")
            print(f"  F1 Score:  {f1:.4f}\n")
        
        # Select best model (prioritize recall for security)
        best_model_name = max(results.items(), key=lambda x: (x[1]['recall'], x[1]['f1']))[0]
        self.model = results[best_model_name]['model']
        
        print(f"Selected model: {best_model_name}")
        print(f"\nFinal Evaluation Metrics:")
        print(f"Accuracy:  {results[best_model_name]['accuracy']:.4f}")
        print(f"Precision: {results[best_model_name]['precision']:.4f}")
        print(f"Recall:    {results[best_model_name]['recall']:.4f}")
        print(f"F1 Score:  {results[best_model_name]['f1']:.4f}")
        
        # Confusion matrix
        cm = confusion_matrix(y_test, results[best_model_name]['predictions'])
        print("\nConfusion Matrix:")
        print(cm)
        
        # Plot confusion matrix
        plt.figure(figsize=(8, 6))
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues')
        plt.title(f'Confusion Matrix - {best_model_name}')
        plt.ylabel('True Label')
        plt.xlabel('Predicted Label')
        plt.savefig('/mnt/c/Users/sruth/Downloads/phishing-detector/phishing-detector/model/confusion_matrix.png')
        print("Confusion matrix saved to confusion_matrix.png")
        
        return results[best_model_name]
    
    def predict(self, text):
        """
        Predict if text is phishing
        """
        processed = self.preprocess_text(text)
        X_tfidf = self.vectorizer.transform([processed])
        X_additional = self.extract_features([processed])
        
        from scipy.sparse import hstack
        X = hstack([X_tfidf, X_additional])
        
        prediction = self.model.predict(X)[0]
        probability = self.model.predict_proba(X)[0]
        
        return {
            'is_phishing': bool(prediction),
            'confidence': float(max(probability)),
            'phishing_probability': float(probability[1] if len(probability) > 1 else probability[0])
        }
    
    def save_model(self, path='phishing_model.pkl'):
        """
        Save trained model and vectorizer
        """
        with open(path, 'wb') as f:
            pickle.dump({
                'model': self.model,
                'vectorizer': self.vectorizer,
                'feature_names': self.feature_names
            }, f)
        print(f"Model saved to {path}")
    
    def load_model(self, path='phishing_model.pkl'):
        """
        Load trained model
        """
        with open(path, 'rb') as f:
            data = pickle.load(f)
            self.model = data['model']
            self.vectorizer = data['vectorizer']
            self.feature_names = data['feature_names']
        print(f"Model loaded from {path}")


def create_sample_dataset():
    """
    Create a sample dataset for demonstration
    In production, replace with real phishing dataset
    """
    phishing_samples = [
        "URGENT: Your account has been suspended. Click here to verify your identity immediately.",
        "Your PayPal account requires immediate verification. Update your password now or lose access.",
        "Congratulations! You've won $1000. Click this link to claim your prize before it expires.",
        "Security Alert: Unusual activity detected. Confirm your login credentials to secure your account.",
        "Your bank account will be closed. Update your information at http://secure-bank-verify.com",
        "FINAL NOTICE: Your payment is overdue. Click here to avoid account termination.",
        "Verify your email immediately or your account will be permanently deleted.",
        "You have a pending refund. Click here to claim your money before the deadline.",
        "Your package cannot be delivered. Update shipping information urgently.",
        "IRS Notice: You have unpaid taxes. Pay immediately to avoid legal action.",
        "Your credit card has been charged $500. If this wasn't you, verify your account now.",
        "Amazon: Your order cannot be processed. Update payment method immediately.",
        "Microsoft Security Alert: Your computer is infected. Download our tool now.",
        "Your Netflix subscription will expire. Update billing information to continue service.",
        "URGENT: Someone tried to access your account. Reset your password immediately.",
        "You're eligible for a tax refund. Click here to claim your money.",
        "Your Apple ID has been locked. Verify your identity to restore access.",
        "Warning: Your email account is full. Click here to increase storage.",
        "Confirm your lottery winnings. Transfer fee required to release your prize.",
        "Your Facebook account will be deleted. Click here to verify within 24 hours.",
    ]
    
    legitimate_samples = [
        "Hi team, please review the quarterly report I sent yesterday and provide feedback by Friday.",
        "Thank you for your order. Your package will arrive in 3-5 business days.",
        "Meeting reminder: Project sync scheduled for tomorrow at 2 PM in Conference Room B.",
        "Your subscription renewal is coming up next month. No action needed at this time.",
        "Welcome to our newsletter! Here are this week's top articles and updates.",
        "Your flight booking is confirmed. Check-in opens 24 hours before departure.",
        "Monthly statement now available. You can view it in your account dashboard.",
        "Thanks for attending our webinar. Here's a link to the recording and slides.",
        "Your application has been received. We'll contact you within 5-7 business days.",
        "New features added to your account. Learn more in our latest product update.",
        "Reminder: Your dentist appointment is scheduled for next Tuesday at 10 AM.",
        "Thanks for your purchase! Your receipt is attached to this email.",
        "Your library books are due next week. You can renew them online if needed.",
        "Course enrollment is now open. Classes start on September 15th.",
        "Your annual report is ready for download in the client portal.",
        "Thank you for your feedback. We're working on improvements based on your suggestions.",
        "Your reservation is confirmed for Friday, February 20th at 7:30 PM.",
        "Newsletter: Here are 5 productivity tips to help you this month.",
        "Your warranty registration is complete. Keep this email for your records.",
        "Event reminder: Community meetup this Saturday at the library.",
    ]
    
    # Create DataFrame
    texts = phishing_samples + legitimate_samples
    labels = [1] * len(phishing_samples) + [0] * len(legitimate_samples)
    
    df = pd.DataFrame({'text': texts, 'label': labels})
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)  # Shuffle
    
    return df


if __name__ == '__main__':
    print("=" * 60)
    print("Phishing Detection Model Training Pipeline")
    print("=" * 60)
    
    # Create sample dataset
    print("\nCreating sample dataset...")
    df = create_sample_dataset()
    print(f"Dataset size: {len(df)} samples")
    print(f"Phishing samples: {sum(df['label'] == 1)}")
    print(f"Legitimate samples: {sum(df['label'] == 0)}")
    
    # Save dataset
    df.to_csv('/mnt/c/Users/sruth/Downloads/phishing-detector/phishing-detector/datasets/training_data.csv', index=False)
    print("Dataset saved to datasets/training_data.csv")
    
    # Initialize and train model
    print("\n" + "=" * 60)
    detector = PhishingDetector()
    results = detector.train(df['text'].values, df['label'].values)
    
    # Save model
    print("\n" + "=" * 60)
    detector.save_model('/mnt/c/Users/sruth/Downloads/phishing-detector/phishing-detector/model/phishing_model.pkl')
    
    # Test predictions
    print("\n" + "=" * 60)
    print("Testing predictions:")
    print("=" * 60)
    
    test_cases = [
        "URGENT: Verify your account now or it will be suspended!",
        "Hi, just following up on our meeting from last week.",
    ]
    
    for test_text in test_cases:
        result = detector.predict(test_text)
        print(f"\nText: {test_text[:60]}...")
        print(f"Is Phishing: {result['is_phishing']}")
        print(f"Confidence: {result['confidence']:.2%}")
        print(f"Phishing Probability: {result['phishing_probability']:.2%}")
    
    print("\n" + "=" * 60)
    print("Training complete!")
    print("=" * 60)
