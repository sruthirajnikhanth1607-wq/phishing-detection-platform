# System Architecture

## Overview

The Phishing Detection Platform is a full-stack application that combines machine learning, natural language processing, and threat intelligence to identify phishing attempts in real-time.

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                         User Interface                       │
│                      (React Frontend)                        │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │  Input   │  │   Risk   │  │   URL    │  │  Safety  │   │
│  │  Panel   │  │Dashboard │  │ Analysis │  │  Advice  │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
└───────────────────────────┬─────────────────────────────────┘
                            │ HTTP/REST API
                            │
┌───────────────────────────▼─────────────────────────────────┐
│                      API Gateway                             │
│                     (FastAPI Server)                         │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  • Input validation & sanitization                    │  │
│  │  • Request routing                                     │  │
│  │  • Response formatting                                 │  │
│  │  • Error handling                                      │  │
│  │  • CORS management                                     │  │
│  └──────────────────────────────────────────────────────┘  │
└─────┬────────────────────┬─────────────────────┬───────────┘
      │                    │                     │
      │                    │                     │
┌─────▼────────┐  ┌────────▼────────┐  ┌────────▼────────┐
│   ML Model   │  │  URL Threat     │  │ Explainability  │
│   Engine     │  │   Analyzer      │  │    Engine       │
└──────────────┘  └─────────────────┘  └─────────────────┘
```

## Component Details

### 1. Frontend Layer (React)

**Technology**: React 18, Tailwind CSS, Lucide Icons

**Responsibilities**:
- User input collection
- Real-time visualization
- Results presentation
- User interaction handling

**Key Components**:

#### Input Panel
- Large textarea for message input
- Character counter
- Submit button with loading state
- Error display

#### Risk Dashboard
- Risk score gauge (0-100%)
- Color-coded classification
- Confidence display
- Threat indicator count

#### Highlighted Message Viewer
- Syntax highlighting for suspicious phrases
- Color-coded categories:
  - 🟠 Orange: Urgency
  - 🔴 Red: Credentials/Threats
  - 🟡 Yellow: Financial
  - 🟣 Pink: Suspicious patterns

#### URL Threat Table
- Sortable/filterable table
- Per-URL risk assessment
- HTTPS status indicator
- Risk factors breakdown

#### Safety Recommendations
- Context-aware guidance
- Action items for users
- Security best practices

### 2. Backend Layer (FastAPI)

**Technology**: FastAPI, Python 3.10+, Uvicorn

**Endpoints**:

```
GET  /              - Root/welcome
GET  /health        - Health check
POST /analyze       - Main analysis endpoint
GET  /stats         - Platform statistics
GET  /docs          - Auto-generated API docs
```

**Key Features**:
- Async request handling
- Automatic OpenAPI documentation
- Pydantic validation
- CORS middleware
- Rate limiting (future)

**Security Measures**:
- Input length limits
- Content sanitization
- Type validation
- Error message sanitization
- HTTPS in production

### 3. ML Model Engine

**Technology**: scikit-learn, pandas, numpy

**Pipeline Stages**:

#### Stage 1: Preprocessing
```python
Input Text
    ↓
Lowercase conversion
    ↓
URL/Email tokenization
    ↓
Special character removal
    ↓
Whitespace normalization
    ↓
Processed Text
```

#### Stage 2: Feature Extraction
```python
Processed Text
    ↓
┌─────────────────┬─────────────────┐
│   TF-IDF        │   Custom        │
│   Features      │   Features      │
│                 │                 │
│ • Unigrams      │ • URL count     │
│ • Bigrams       │ • Urgency count │
│ • Trigrams      │ • Credential    │
│                 │ • Financial     │
│                 │ • Text length   │
└─────────────────┴─────────────────┘
    ↓
Combined Feature Vector
```

#### Stage 3: Classification
```python
Feature Vector
    ↓
┌────────────────────────────────┐
│  Ensemble of Classifiers       │
│                                │
│  • Logistic Regression         │
│  • Random Forest               │
│  • Naive Bayes                 │
│                                │
│  (Best model selected by       │
│   recall and F1 score)         │
└────────────────────────────────┘
    ↓
Prediction + Confidence Score
```

**Model Selection Criteria**:
1. Recall (primary) - minimize false negatives
2. F1 Score (secondary) - balance precision/recall
3. Accuracy (tertiary)

### 4. URL Threat Analyzer

**Technology**: Python regex, urllib

**Analysis Pipeline**:

```python
Input: Message Text
    ↓
URL Extraction
 • Regex pattern matching
 • Protocol detection
 • Domain parsing
    ↓
Per-URL Analysis
 ├─ Protocol Check (HTTP/HTTPS)
 ├─ IP Address Detection
 ├─ Domain Length Analysis
 ├─ Suspicious Character Detection
 ├─ TLD Verification
 ├─ Typosquatting Check
 ├─ Subdomain Count
 ├─ Numeric Character Ratio
 ├─ URL Shortener Detection
 └─ Path Complexity Analysis
    ↓
Risk Score Calculation (0-100)
    ↓
Risk Level Classification
 • High: 70-100
 • Medium: 40-69
 • Low: 0-39
```

**Typosquatting Detection**:
- Character substitution (0→o, 1→l, 3→e)
- Known brand variants database
- Fuzzy matching algorithms

### 5. Explainability Engine

**Technology**: Python regex, pattern matching

**Detection Categories**:

| Category | Patterns | Color |
|----------|----------|-------|
| Urgency | urgent, immediate, expire, deadline | Orange |
| Credentials | password, verify, login, account | Red |
| Threats | suspend, terminate, lock, warning | Bright Red |
| Financial | prize, refund, payment, bank | Gold |
| Suspicious | click here, congratulations | Pink |

**Processing Flow**:

```python
Input Text
    ↓
Pattern Matching (Regex)
 ├─ Urgency indicators
 ├─ Credential requests
 ├─ Threat language
 ├─ Financial terms
 └─ Suspicious patterns
    ↓
Span Extraction
 • Start position
 • End position
 • Category
 • Matched text
    ↓
HTML Generation
 • Syntax highlighting
 • Color coding
 • Tooltip support
    ↓
Recommendations Generation
 • Context-aware advice
 • Priority ordering
 • Deduplication
```

## Data Flow

### Analysis Request Flow

```
1. User pastes message
        ↓
2. Frontend validates input
        ↓
3. POST /analyze request
        ↓
4. Backend receives & validates
        ↓
5. Parallel processing:
   ├─ ML model prediction
   ├─ URL extraction & analysis
   └─ Explainability analysis
        ↓
6. Results aggregation
        ↓
7. Risk score calculation
        ↓
8. JSON response generation
        ↓
9. Frontend rendering
        ↓
10. User sees results
```

## Scalability Considerations

### Current Architecture (MVP)
- Synchronous processing
- Single-server deployment
- In-memory model loading
- No caching layer

### Production Enhancements

#### Horizontal Scaling
```
                    ┌─────────────┐
                    │ Load        │
User ─────────────> │ Balancer    │
                    └─────┬───────┘
                          │
         ┌────────────────┼────────────────┐
         │                │                │
    ┌────▼────┐      ┌────▼────┐     ┌────▼────┐
    │ API     │      │ API     │     │ API     │
    │ Server 1│      │ Server 2│ ... │ Server N│
    └─────────┘      └─────────┘     └─────────┘
         │                │                │
         └────────────────┼────────────────┘
                          │
                    ┌─────▼───────┐
                    │   Model     │
                    │   Service   │
                    └─────────────┘
```

#### Caching Strategy
```
Request
    ↓
Redis Cache Check
    ├─ Hit → Return cached result
    └─ Miss → Process & cache
```

#### Async Processing
```
User Request
    ↓
Job Queue (Celery/RQ)
    ↓
Worker Pool
    ↓
Result Store
    ↓
Webhook/Polling
```

## Security Architecture

### Defense Layers

```
┌─────────────────────────────────────┐
│ Layer 1: Input Validation           │
│  • Length limits                    │
│  • Type checking                    │
│  • Sanitization                     │
└───────────────┬─────────────────────┘
                │
┌───────────────▼─────────────────────┐
│ Layer 2: Application Security       │
│  • CORS policies                    │
│  • Rate limiting                    │
│  • Authentication (future)          │
└───────────────┬─────────────────────┘
                │
┌───────────────▼─────────────────────┐
│ Layer 3: Infrastructure              │
│  • HTTPS/TLS                        │
│  • Firewall rules                   │
│  • DDoS protection                  │
└─────────────────────────────────────┘
```

## Performance Metrics

### Current Performance

| Metric | Value |
|--------|-------|
| Average response time | 100-300ms |
| ML inference time | 50-100ms |
| URL analysis time | 20-50ms |
| Max concurrent requests | 100+ |
| Model memory footprint | ~50MB |

### Optimization Targets

| Metric | Current | Target |
|--------|---------|--------|
| Response time | 200ms | <100ms |
| Throughput | 10 req/s | 1000 req/s |
| Model size | 50MB | 20MB |
| Cold start time | 2s | <500ms |

## Monitoring & Observability

### Key Metrics to Track

**Application Metrics**:
- Request rate
- Error rate
- Response latency (p50, p95, p99)
- Model inference time

**Business Metrics**:
- Total analyses performed
- Phishing detection rate
- False positive rate
- User engagement

**Infrastructure Metrics**:
- CPU utilization
- Memory usage
- Disk I/O
- Network bandwidth

## Future Architecture Enhancements

### Phase 2
- User authentication & sessions
- Scan history database
- Real-time notifications
- Browser extension

### Phase 3
- External API integrations (VirusTotal, PhishTank)
- BERT/transformer models
- Multi-language support
- Mobile apps

### Phase 4
- Enterprise features
- API rate limiting tiers
- Custom model training
- White-label solutions

## Deployment Architecture

### Development
```
localhost:3000 (Frontend)
localhost:8000 (Backend)
```

### Production
```
cdn.example.com (Frontend - CDN)
    ↓
api.example.com (Backend - Load Balanced)
    ↓
db.example.com (Database - if needed)
```

## Technology Decisions

### Why React?
- Component reusability
- Rich ecosystem
- Industry standard
- Strong hiring pool

### Why FastAPI?
- Modern async support
- Automatic documentation
- Type safety with Pydantic
- High performance
- Python ML ecosystem

### Why scikit-learn?
- Production-ready
- Well-documented
- Lightweight
- Fast training & inference
- Industry standard

### Why TF-IDF?
- Interpretable features
- Fast computation
- Effective for text classification
- Low resource requirements

## Conclusion

This architecture provides a solid foundation for a production-grade phishing detection platform while maintaining simplicity and clarity for educational purposes. The modular design allows for easy enhancement and scaling as requirements grow.
