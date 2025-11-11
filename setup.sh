#!/bin/bash

echo "🎵 Setting up AI Music Composition Tool..."
echo ""

# Check Python version
echo "Checking Python version..."
python3 --version

# Create virtual environment
echo ""
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install Python dependencies
echo ""
echo "Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

echo ""
echo "✅ Backend setup complete!"
echo ""
echo "To start the backend server, run:"
echo "  source venv/bin/activate"
echo "  cd backend && python app.py"
echo ""
echo "Setting up frontend..."
echo ""

# Check Node.js version
if command -v node &> /dev/null; then
    node --version
else
    echo "⚠️  Node.js not found. Please install Node.js to run the frontend."
    exit 1
fi

# Install frontend dependencies
cd frontend
npm install

echo ""
echo "✅ Frontend setup complete!"
echo ""
echo "To start the frontend, run:"
echo "  cd frontend && npm start"
echo ""
echo "🎉 Setup complete! Start both servers to use the application."

