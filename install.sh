#!/bin/bash
set -e

echo "🎉 Installing Crappy — The Useless Messenger"
echo ""

# Detect OS
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    OS="linux"
elif [[ "$OSTYPE" == "darwin"* ]]; then
    OS="macos"
else
    echo "❌ Unsupported OS: $OSTYPE"
    exit 1
fi

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "📍 Install location: $SCRIPT_DIR"

# Install Python dependencies
echo ""
echo "📦 Installing Python dependencies..."

# Try different methods based on what's available
if command -v pipx &> /dev/null; then
    echo "  Using pipx (recommended)..."
    pipx install PyQt6 || true
elif command -v pip3 &> /dev/null; then
    echo "  Using pip3 --user..."
    pip3 install --user PyQt6 || {
        echo "  ⚠️  pip3 --user failed, trying --break-system-packages..."
        pip3 install --break-system-packages PyQt6 2>/dev/null || true
    }
elif command -v pip &> /dev/null; then
    echo "  Using pip --user..."
    pip install --user PyQt6 || {
        echo "  ⚠️  pip --user failed, trying --break-system-packages..."
        pip install --break-system-packages PyQt6 2>/dev/null || true
    }
else
    echo "❌ pip/pipx not found. Please install Python 3 and pip."
    exit 1
fi

# Verify PyQt6 is installed
if ! python3 -c "import PyQt6" 2>/dev/null; then
    echo "⚠️  Warning: PyQt6 installation may have failed. Trying to continue..."
fi

echo "✓ Dependencies installed"

# Make crappy executable
echo ""
echo "🔧 Setting up executable..."
chmod +x "$SCRIPT_DIR/crappy.py"

# Create bin symlink
BIN_DIR="$HOME/.local/bin"
mkdir -p "$BIN_DIR"
ln -sf "$SCRIPT_DIR/crappy.py" "$BIN_DIR/crappy" 2>/dev/null || {
    echo "⚠️  Could not create symlink in ~/.local/bin"
}

echo "✓ Executable setup complete"

# Linux-specific setup
if [ "$OS" = "linux" ]; then
    echo ""
    echo "🐧 Setting up Linux integration..."

    # Install .desktop file
    DESKTOP_DIR="$HOME/.local/share/applications"
    mkdir -p "$DESKTOP_DIR"

    # Create a temporary .desktop file with the correct path
    DESKTOP_FILE="$DESKTOP_DIR/crappy.desktop"
    sed "s|%INSTALL_PATH%|$SCRIPT_DIR|g" "$SCRIPT_DIR/crappy.desktop" > "$DESKTOP_FILE"
    chmod 644 "$DESKTOP_FILE"
    echo "✓ Desktop file installed to $DESKTOP_FILE"

    # Install icon (if we have one)
    if [ -f "$SCRIPT_DIR/crappy.svg" ]; then
        ICON_DIR="$HOME/.local/share/icons/hicolor/scalable/apps"
        mkdir -p "$ICON_DIR"
        cp "$SCRIPT_DIR/crappy.svg" "$ICON_DIR/crappy.svg"
        echo "✓ Icon installed to $ICON_DIR"
    fi

    # Update desktop database (if available)
    if command -v update-desktop-database &> /dev/null; then
        update-desktop-database "$DESKTOP_DIR" 2>/dev/null || true
    fi
fi

# macOS-specific setup
if [ "$OS" = "macos" ]; then
    echo ""
    echo "🍎 Setting up macOS integration..."
    echo "✓ macOS setup complete (run 'crappy' to start)"
fi

echo ""
echo "✅ Installation complete!"
echo ""
echo "🚀 You can now run Crappy in several ways:"
echo "   1. Command line:  crappy"
echo "   2. Application menu (Linux)"
echo "   3. Direct:        $SCRIPT_DIR/crappy.py"
echo ""
echo "⚙️  To uninstall:"
echo "   rm ~/.local/bin/crappy"
echo "   rm ~/.local/share/applications/crappy.desktop"
echo "   rm ~/.local/share/icons/hicolor/scalable/apps/crappy.svg"
echo ""
echo "💡 Tips:"
echo "   - Press Ctrl+C to exit"
echo "   - Edit MESSAGES list in crappy.py to customize messages"
echo "   - Crappy will randomly appear every 1-10 minutes"
echo ""
