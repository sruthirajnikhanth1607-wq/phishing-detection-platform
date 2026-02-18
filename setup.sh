#!/bin/bash

echo "=========================================="
echo "Phishing Detection Platform Setup"
echo "=========================================="
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8+ first."
    exit 1
fi
echo "✓ Python found: $(python3 --version)"

# Check Node.js
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed. Please install Node.js 16+ first."
    exit 1
fi
echo "✓ Node.js found: $(node --version)"

# Setup Backend
echo ""
echo "Setting up backend..."
cd backend || exit

# Create virtual environment
python3 -m venv venv
echo "✓ Virtual environment created"

# Activate virtual environment
source venv/bin/activate || . venv/Scripts/activate
echo "✓ Virtual environment activated"

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
echo "✓ Backend dependencies installed"

cd ..

# Train Model
echo ""
echo "Training ML model..."
cd model || exit
python train_model.py
echo "✓ Model trained and saved"

cd ..

# Setup Frontend
echo ""
echo "Setting up frontend..."
cd frontend || exit

# Install dependencies
npm install
echo "✓ Frontend dependencies installed"

cd ..

# Create .env files
echo ""
echo "Creating configuration files..."

# Backend .env
cat > backend/.env << EOF
# Backend Configuration
HOST=0.0.0.0
PORT=8000
DEBUG=True

# CORS Origins (update for production)
CORS_ORIGINS=["http://localhost:3000"]
EOF

# Frontend .env
cat > frontend/.env << EOF
# Frontend Configuration
REACT_APP_API_URL=http://localhost:8000
EOF

echo "✓ Configuration files created"

# Create run scripts
echo ""
echo "Creating run scripts..."

# Backend run script
cat > run-backend.sh << 'EOF'
#!/bin/bash
cd backend
source venv/bin/activate || . venv/Scripts/activate
python main.py
EOF
chmod +x run-backend.sh

# Frontend run script
cat > run-frontend.sh << 'EOF'
#!/bin/bash
cd frontend
npm start
EOF
chmod +x run-frontend.sh

# Combined run script
cat > run-all.sh << 'EOF'
#!/bin/bash
echo "Starting Phishing Detection Platform..."
echo ""

# Start backend in background
echo "Starting backend server..."
./run-backend.sh &
BACKEND_PID=$!

# Wait for backend to start
sleep 5

# Start frontend
echo "Starting frontend..."
./run-frontend.sh

# Cleanup on exit
trap "kill $BACKEND_PID" EXIT
EOF
chmod +x run-all.sh

echo "✓ Run scripts created"

# Final message
echo ""
echo "=========================================="
echo "✅ Setup Complete!"
echo "=========================================="
echo ""
echo "To run the application:"
echo ""
echo "Option 1 - Run both (recommended):"
echo "  ./run-all.sh"
echo ""
echo "Option 2 - Run separately:"
echo "  Terminal 1: ./run-backend.sh"
echo "  Terminal 2: ./run-frontend.sh"
echo ""
echo "The application will be available at:"
echo "  Frontend: http://localhost:3000"
echo "  Backend API: http://localhost:8000"
echo "  API Docs: http://localhost:8000/docs"
echo ""
echo "=========================================="
