#!/bin/bash

# 4rchive Installation Script
# This script installs 4rchive to make it callable by name from anywhere

set -e  # Exit on any error

echo "🎒 Installing 4rchive - Modern Unarchiver"
echo "=========================================="

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Check if Python 3 is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Error: Python 3 is required but not installed."
    echo "Please install Python 3 and try again."
    exit 1
fi

# Check if pip is available
if ! command -v pip3 &> /dev/null; then
    echo "❌ Error: pip3 is required but not installed."
    echo "Please install pip3 and try again."
    exit 1
fi

echo "📦 Installing Python dependencies..."
pip3 install -r "$SCRIPT_DIR/requirements.txt"

echo "🔧 Making 4rchive executable..."
chmod +x "$SCRIPT_DIR/main.py"

# Create ~/.local/bin if it doesn't exist
mkdir -p ~/.local/bin

echo "🔗 Creating symbolic link..."
ln -sf "$SCRIPT_DIR/main.py" ~/.local/bin/4rchive

# Check if ~/.local/bin is in PATH
if [[ ":$PATH:" != *":$HOME/.local/bin:"* ]]; then
    echo "⚠️  Warning: ~/.local/bin is not in your PATH."
    echo "Adding it to your shell configuration..."
    
    # Detect shell and add to appropriate config file
    if [[ "$SHELL" == *"zsh"* ]]; then
        echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc
        echo "✅ Added to ~/.zshrc"
        echo "Please run: source ~/.zshrc"
    elif [[ "$SHELL" == *"bash"* ]]; then
        echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
        echo "✅ Added to ~/.bashrc"
        echo "Please run: source ~/.bashrc"
    else
        echo "Please add ~/.local/bin to your PATH manually."
    fi
fi

echo ""
echo "✅ Installation complete!"
echo ""
echo "🎉 You can now use 4rchive from anywhere:"
echo "   • 4rchive --help"
echo "   • 4rchive extract archive.zip"
echo "   • 4rchive list archive.zip"
echo "   • 4rchive info archive.zip"
echo ""
echo "📖 For more information, see the README.md file."
echo ""
echo "�� Happy archiving!"
