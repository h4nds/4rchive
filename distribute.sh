#!/bin/bash

# 4rchive Distribution Script
# This script creates a distributable package of 4rchive

set -e

echo "📦 4rchive Distribution Script"
echo "=============================="
echo ""

# Get version from config
VERSION="1.0.1"
DIST_NAME="4rchive-v${VERSION}"

echo "🎯 Creating distribution package: ${DIST_NAME}"
echo ""

# Create distribution directory
DIST_DIR="../${DIST_NAME}"
mkdir -p "$DIST_DIR"

echo "📁 Copying files..."
# Copy all necessary files
cp -r src/ "$DIST_DIR/"
cp main.py "$DIST_DIR/"
cp requirements.txt "$DIST_DIR/"
cp README.md "$DIST_DIR/"
cp install.sh "$DIST_DIR/"
cp 4RCHIVE_COMMANDS.txt "$DIST_DIR/"
cp .gitignore "$DIST_DIR/"

# Create a simple setup script
cat > "$DIST_DIR/setup.sh" << 'EOF'
#!/bin/bash

echo "🎒 Installing 4rchive..."
echo "========================"

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Error: Python 3 is required"
    exit 1
fi

# Install dependencies
echo "📦 Installing dependencies..."
pip3 install -r requirements.txt

# Make executable
echo "🔧 Making 4rchive executable..."
chmod +x main.py

# Create symlink
echo "🔗 Creating symlink..."
mkdir -p ~/.local/bin
ln -sf "$(pwd)/main.py" ~/.local/bin/4rchive

echo ""
echo "✅ Installation complete!"
echo "🎉 You can now use: 4rchive --help"
echo ""
echo "📖 For more information, see: 4RCHIVE_COMMANDS.txt"
EOF

chmod +x "$DIST_DIR/setup.sh"

# Create a quick start guide
cat > "$DIST_DIR/QUICK_START.txt" << 'EOF'
4RCHIVE - QUICK START GUIDE
===========================

🎒 4rchive is a beautiful, modern unarchiver for your terminal.

INSTALLATION:
1. Run: ./setup.sh
2. Or manually:
   pip3 install -r requirements.txt
   chmod +x main.py
   ln -sf "$(pwd)/main.py" ~/.local/bin/4rchive

USAGE:
• 4rchive extract archive.zip
• 4rchive list archive.zip
• 4rchive info archive.zip
• 4rchive config --ascii-style books

CUSTOMIZATION:
• 4rchive config --author "Your Name"
• 4rchive config --tagline "Custom Tagline"
• 4rchive config --show-author

FEATURES:
• Beautiful terminal UI with progress bars
• Multi-format support (ZIP, RAR, 7Z, TAR, etc.)
• Customizable ASCII art and branding
• Real-time progress tracking
• Cross-platform compatibility

For detailed documentation, see: 4RCHIVE_COMMANDS.txt

Happy archiving! 🎒✨
EOF

echo "📋 Creating archive..."
cd ..
tar -czf "${DIST_NAME}.tar.gz" "$DIST_NAME/"

echo ""
echo "✅ Distribution package created!"
echo ""
echo "📦 Files created:"
echo "  • ${DIST_NAME}.tar.gz (main distribution)"
echo "  • ${DIST_NAME}/ (unpacked directory)"
echo ""
echo "🚀 Distribution options:"
echo "1. Share the .tar.gz file directly"
echo "2. Upload to file sharing services (Google Drive, Dropbox, etc.)"
echo "3. Host on your own website"
echo "4. Share via email or messaging"
echo "5. Use alternative Git platforms (GitLab, Codeberg, etc.)"
echo ""
echo "📖 Installation instructions for others:"
echo "tar -xzf ${DIST_NAME}.tar.gz"
echo "cd ${DIST_NAME}"
echo "./setup.sh"
echo ""
echo "🎉 Your 4rchive project is ready to share!"
