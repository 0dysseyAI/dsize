#!/bin/bash

# Ensure Nuitka is installed
if ! command -v nuitka &> /dev/null
then
    echo "Nuitka could not be found. Please install it using 'pip install nuitka'."
    exit 1
fi

# Build the script
# --onefile: Create a single executable
# --standalone: Include all dependencies
# --remove-output: Delete the build directory after completion
# --output-dir: The directory where the resulting binary will be placed
# --output-filename: The name of the resulting binary
mkdir -p linux-build
nuitka --onefile --standalone --remove-output --output-dir=linux-build --output-filename=dsize dsize.py

if [ $? -eq 0 ]; then
    echo "------------------------------------------------"
    echo "Build successful! Created: ./linux-build/dsize"
    echo "------------------------------------------------"
else
    echo "Build failed."
    exit 1
fi
