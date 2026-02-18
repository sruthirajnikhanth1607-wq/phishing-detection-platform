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
