# Quick Start Guide

Get the Phishing Detection Platform running in under 5 minutes!

## Prerequisites

- Python 3.8+ installed
- Node.js 16+ installed
- Terminal/Command line access

## Installation

### 1. Clone or Download

```bash
# If you have git
git clone <repository-url>
cd phishing-detector

# Or download and extract the ZIP file
```

### 2. Automated Setup (Recommended)

```bash
# Make setup script executable
chmod +x setup.sh

# Run setup (installs everything)
./setup.sh
```

This will:
- ✓ Create Python virtual environment
- ✓ Install backend dependencies
- ✓ Train ML model
- ✓ Install frontend dependencies
- ✓ Create configuration files

### 3. Manual Setup (Alternative)

If automated setup doesn't work:

#### Backend Setup
```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
cd ..
```

#### Train Model
```bash
cd model
python train_model.py
cd ..
```

#### Frontend Setup
```bash
cd frontend
npm install
cd ..
```

## Running the Application

### Option 1: Run Both Together (Easiest)

```bash
./run-all.sh
```

This starts both frontend and backend automatically.

### Option 2: Run Separately

**Terminal 1 - Backend:**
```bash
cd backend
source venv/bin/activate  # On Windows: venv\Scripts\activate
python main.py
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm start
```

## Access the Application

Once running, open your browser:

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## Testing It Out

### Test 1: Phishing Email

Paste this into the analyzer:

```
URGENT: Your account has been suspended due to suspicious activity.

You must verify your identity immediately by clicking the link below
and entering your password. Failure to act within 24 hours will result
in permanent account closure.

Click here: http://secure-verify-account.tk

Act now to restore access!
```

**Expected Result**: High risk score (70-95%), classified as Phishing

### Test 2: Legitimate Email

Paste this:

```
Hi team,

Thank you for attending yesterday's project meeting. As discussed, 
please review the quarterly report I sent and provide your feedback 
by Friday.

The next sync is scheduled for Tuesday at 2 PM in Conference Room B.

Best regards,
Sarah
```

**Expected Result**: Low risk score (0-30%), classified as Legitimate

## Features to Try

1. **Risk Dashboard** - See the color-coded risk score
2. **Threat Indicators** - Review what was detected
3. **Highlighted Text** - View suspicious phrases highlighted
4. **URL Analysis** - Check embedded link threats
5. **Recommendations** - Read safety advice

## Common Issues

### "Port already in use"

```bash
# Kill process on port 8000 (backend)
lsof -ti:8000 | xargs kill -9

# Kill process on port 3000 (frontend)
lsof -ti:3000 | xargs kill -9
```

### "Model file not found"

```bash
cd model
python train_model.py
```

### "Module not found"

```bash
# Backend modules
cd backend
source venv/bin/activate
pip install -r requirements.txt

# Frontend modules
cd frontend
npm install
```

### CORS errors in browser

Make sure both frontend and backend are running on correct ports:
- Frontend: 3000
- Backend: 8000

## API Testing

### Using curl

```bash
# Health check
curl http://localhost:8000/health

# Analyze message
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{"text":"URGENT: Verify your account now!"}'
```

### Using Postman

1. Import collection from API docs
2. Send POST to `http://localhost:8000/analyze`
3. Body (JSON):
```json
{
  "text": "Your message here"
}
```

## Next Steps

### For Development

1. **Modify the frontend**: Edit `frontend/src/App.jsx`
2. **Modify the backend**: Edit `backend/main.py`
3. **Improve the model**: Edit `model/train_model.py`
4. **Add features**: See TODO.md for ideas

### For Deployment

1. Follow `docs/deployment.md`
2. Choose hosting platform (Vercel + Render recommended)
3. Deploy and get live URL
4. Add to portfolio

### For Learning

1. Read `docs/architecture.md` to understand the system
2. Review ML model training in `model/train_model.py`
3. Study URL analysis in `model/url_analyzer.py`
4. Explore explainability in `model/explainer.py`

## Project Structure

```
phishing-detector/
├── backend/          # FastAPI server
├── frontend/         # React application
├── model/           # ML models and training
├── datasets/        # Training data
├── docs/            # Documentation
├── setup.sh         # Automated setup
├── run-all.sh       # Run both services
└── README.md        # Main documentation
```

## Commands Reference

### Development

```bash
# Start backend
./run-backend.sh

# Start frontend
./run-frontend.sh

# Start both
./run-all.sh

# Train model
cd model && python train_model.py

# Run tests
python -m pytest  # If tests are added
```

### Stop Services

```bash
# Press Ctrl+C in the terminal running the service

# Or kill by port
lsof -ti:8000 | xargs kill -9  # Backend
lsof -ti:3000 | xargs kill -9  # Frontend
```

## Getting Help

1. **Check logs**: Look at terminal output for errors
2. **Review docs**: Read README.md and docs/
3. **Test endpoints**: Use `/health` and `/docs` endpoints
4. **Search errors**: Google the exact error message
5. **Open issue**: Create GitHub issue with details

## Success Criteria

You're ready to use the platform when:

- ✓ Frontend loads at localhost:3000
- ✓ Backend responds at localhost:8000
- ✓ Health check returns {"status": "healthy"}
- ✓ Analysis request returns results
- ✓ Dashboard displays risk scores

## Tips

- **Save test messages**: Keep examples of phishing/legitimate emails
- **Monitor console**: Check browser console and terminal for errors
- **Use API docs**: Visit /docs for interactive API testing
- **Test edge cases**: Try very long messages, empty input, special characters
- **Check response times**: Analysis should complete in <1 second

## Demo for Portfolio

When showing to recruiters:

1. Start with the architecture diagram
2. Explain the ML pipeline
3. Live demo with phishing example
4. Show code walkthrough
5. Discuss security measures
6. Highlight scalability considerations

## Resources

- **API Documentation**: http://localhost:8000/docs
- **Architecture**: docs/architecture.md
- **Deployment**: docs/deployment.md
- **README**: README.md

---

**You're all set! Start analyzing messages and building your cybersecurity portfolio.** 🚀🛡️
