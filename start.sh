#!/bin/bash

echo "🏴‍☠️ PWN BOARD - SSH Access Monitor"
echo "===================================="
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Error: Docker is not installed"
    echo "Please install Docker first: https://docs.docker.com/get-docker/"
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Error: Docker Compose is not installed"
    echo "Please install Docker Compose: https://docs.docker.com/compose/install/"
    exit 1
fi

# Check if config.json exists
if [ ! -f "config.json" ]; then
    echo "❌ Error: config.json not found"
    echo "Please create config.json with your users and machines"
    exit 1
fi

echo "✅ Prerequisites checked"
echo ""
echo "Building and starting Pwn Board..."
echo ""

# Build and run
docker-compose up --build -d

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Pwn Board is running!"
    echo ""
    echo "📊 Access the dashboard at: http://localhost:5000"
    echo ""
    echo "Useful commands:"
    echo "  View logs:     docker-compose logs -f"
    echo "  Stop:          docker-compose down"
    echo "  Restart:       docker-compose restart"
    echo "  Rebuild:       docker-compose up --build"
    echo ""
else
    echo ""
    echo "❌ Error: Failed to start Pwn Board"
    echo "Check the logs with: docker-compose logs"
    exit 1
fi
