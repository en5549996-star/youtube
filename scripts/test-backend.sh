#!/bin/bash
# Test the Modal.com backend with a sample video

set -e

echo "🧪 Testing YouTube Shorts Generator Backend"
echo "==========================================="
echo ""

# Default test URL
TEST_URL="https://www.youtube.com/watch?v=dQw4w9WgXcQ"

if [ ! -z "$1" ]; then
    TEST_URL="$1"
fi

echo "Testing with URL: $TEST_URL"
echo ""

# Test locally with Modal
echo "Running Modal function locally..."
modal run backend/modal_app.py --url "$TEST_URL"

echo ""
echo "✅ Test complete!"
