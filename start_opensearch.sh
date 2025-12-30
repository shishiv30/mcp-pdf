#!/bin/bash
# Start OpenSearch using Docker

echo "🔍 Checking Docker status..."

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker daemon is not running"
    echo "   Please start Docker Desktop and try again"
    exit 1
fi

echo "✅ Docker is running"

# Check if OpenSearch container already exists
if docker ps -a | grep -q "mcp-pdf-opensearch"; then
    echo "📦 Found existing OpenSearch container"
    
    # Check if it's running
    if docker ps | grep -q "mcp-pdf-opensearch"; then
        echo "✅ OpenSearch container is already running"
        echo "   Access at: http://localhost:9200"
        exit 0
    else
        echo "🔄 Starting existing container..."
        docker start mcp-pdf-opensearch
        sleep 5
        if curl -s http://localhost:9200 > /dev/null 2>&1; then
            echo "✅ OpenSearch started successfully!"
            echo "   Access at: http://localhost:9200"
        else
            echo "❌ Failed to start OpenSearch"
            exit 1
        fi
        exit 0
    fi
fi

# Create new OpenSearch container
echo "🚀 Starting new OpenSearch container..."
docker run -d \
  --name mcp-pdf-opensearch \
  -p 9200:9200 \
  -p 9600:9600 \
  -e "discovery.type=single-node" \
  -e "plugins.security.disabled=true" \
  -e "OPENSEARCH_INITIAL_ADMIN_PASSWORD=McpPdf2024!Secure" \
  -e "OPENSEARCH_JAVA_OPTS=-Xms512m -Xmx512m" \
  opensearchproject/opensearch:latest

if [ $? -eq 0 ]; then
    echo "⏳ Waiting for OpenSearch to start (this may take 30-60 seconds)..."
    
    # Wait for OpenSearch to be ready
    max_attempts=30
    attempt=0
    
    while [ $attempt -lt $max_attempts ]; do
        if curl -s http://localhost:9200 > /dev/null 2>&1; then
            echo "✅ OpenSearch started successfully!"
            echo "   Access at: http://localhost:9200"
            echo ""
            echo "To stop OpenSearch: docker stop mcp-pdf-opensearch"
            echo "To remove container: docker rm mcp-pdf-opensearch"
            exit 0
        fi
        attempt=$((attempt + 1))
        echo -n "."
        sleep 2
    done
    
    echo ""
    echo "⚠️  OpenSearch is starting but not ready yet"
    echo "   Check status with: docker logs mcp-pdf-opensearch"
    echo "   Or wait a bit longer and check: curl http://localhost:9200"
else
    echo "❌ Failed to start OpenSearch container"
    exit 1
fi

