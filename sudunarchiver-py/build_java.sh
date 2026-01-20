#!/bin/bash
# Script to build the Java X3 library

set -e

echo "Building Java SUDUnarchiver library..."
echo ""

# Navigate to Java project directory
cd ../sudunarchiver

# Build with Maven
echo "Running Maven build..."
mvn clean package -DskipTests

# Check if build was successful
if [ -f target/sudunarchiver-*.jar ]; then
    echo ""
    echo "✓ Build successful!"
    echo ""
    echo "JAR file created at: $(ls target/sudunarchiver-*.jar)"
    echo ""
    echo "The Python package will automatically find this JAR file."
else
    echo ""
    echo "✗ Build failed - no JAR file was created"
    exit 1
fi
