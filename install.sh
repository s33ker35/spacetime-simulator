#!/bin/bash
# SPACETIME SIMULATOR v6.0 - INSTALLATION SCRIPT

echo "========================================================================"
echo "🌌 SPACETIME SIMULATOR v6.0 INSTALLATION 🌌"
echo "========================================================================"
echo ""

# Check if we're in the right directory
if [ ! -f "spacetime_gui.py" ]; then
    echo "❌ Error: Run this from the spacetime_project directory"
    exit 1
fi

PROJECT_DIR=$(pwd)
INSTALL_DIR="$HOME/.local/spacetime_simulator"
BIN_DIR="$HOME/.local/bin"
DESKTOP_DIR="$HOME/.local/share/applications"
ICON_DIR="$HOME/.local/share/icons"

echo "📁 Installation paths:"
echo "   Project: $PROJECT_DIR"
echo "   Install: $INSTALL_DIR"
echo "   Binary: $BIN_DIR"
echo "   Desktop: $DESKTOP_DIR"
echo ""

# Create directories
echo "📂 Creating directories..."
mkdir -p "$INSTALL_DIR"
mkdir -p "$BIN_DIR"
mkdir -p "$DESKTOP_DIR"
mkdir -p "$ICON_DIR"

# Copy project files
echo "📦 Copying project files..."
cp -r "$PROJECT_DIR"/* "$INSTALL_DIR/"

# Create launcher script
echo "🔧 Creating launcher script..."
cat > "$BIN_DIR/spacetime-simulator" << LAUNCHER
#!/bin/bash
cd "$INSTALL_DIR"
python3 spacetime_gui.py "\$@"
LAUNCHER

chmod +x "$BIN_DIR/spacetime-simulator"

# Create desktop entry
echo "🖥️  Creating desktop entry..."
cat > "$DESKTOP_DIR/spacetime-simulator.desktop" << DESKTOP
[Desktop Entry]
Version=6.0
Type=Application
Name=Spacetime Simulator
GenericName=Physics Simulation
Comment=Scientific spacetime simulation with real NASA data and GR physics
Exec=$BIN_DIR/spacetime-simulator
Icon=applications-science
Terminal=false
Categories=Science;Education;Physics;Astronomy;
Keywords=physics;spacetime;gravity;relativity;simulation;nasa;
StartupNotify=true
Path=$INSTALL_DIR
DESKTOP

chmod +x "$DESKTOP_DIR/spacetime-simulator.desktop"

# Add to PATH if not already there
if [[ ":$PATH:" != *":$BIN_DIR:"* ]]; then
    echo "🔗 Adding to PATH..."
    
    # Determine shell config file
    if [ -n "$BASH_VERSION" ]; then
        SHELL_CONFIG="$HOME/.bashrc"
    elif [ -n "$ZSH_VERSION" ]; then
        SHELL_CONFIG="$HOME/.zshrc"
    else
        SHELL_CONFIG="$HOME/.profile"
    fi
    
    echo "" >> "$SHELL_CONFIG"
    echo "# Spacetime Simulator" >> "$SHELL_CONFIG"
    echo "export PATH=\"\$PATH:$BIN_DIR\"" >> "$SHELL_CONFIG"
    
    echo "   Added to: $SHELL_CONFIG"
    echo "   Run: source $SHELL_CONFIG"
fi

# Create uninstall script
echo "🗑️  Creating uninstall script..."
cat > "$INSTALL_DIR/uninstall.sh" << UNINSTALL
#!/bin/bash
echo "Uninstalling Spacetime Simulator v6.0..."
rm -rf "$INSTALL_DIR"
rm -f "$BIN_DIR/spacetime-simulator"
rm -f "$DESKTOP_DIR/spacetime-simulator.desktop"
echo "✓ Uninstalled"
UNINSTALL

chmod +x "$INSTALL_DIR/uninstall.sh"

# Update desktop database
if command -v update-desktop-database &> /dev/null; then
    echo "🔄 Updating desktop database..."
    update-desktop-database "$DESKTOP_DIR" 2>/dev/null
fi

# Create README
cat > "$INSTALL_DIR/INSTALLED.txt" << README
SPACETIME SIMULATOR v6.0 - INSTALLED

Installation complete!

LAUNCH OPTIONS:
1. Command line: spacetime-simulator
2. Application menu: Search for "Spacetime Simulator"
3. Direct: $BIN_DIR/spacetime-simulator

PROJECT LOCATION:
$INSTALL_DIR

UNINSTALL:
$INSTALL_DIR/uninstall.sh

DOCUMENTATION:
$INSTALL_DIR/PROJECT_SUMMARY.md

Version: 6.0 (Real Physics Edition)
Installed: $(date)
README

echo ""
echo "========================================================================"
echo "✅ INSTALLATION COMPLETE!"
echo "========================================================================"
echo ""
echo "🚀 Launch with:"
echo "   • Type: spacetime-simulator"
echo "   • Or search 'Spacetime Simulator' in your app menu"
echo ""
echo "📚 Documentation: $INSTALL_DIR/PROJECT_SUMMARY.md"
echo "🗑️  Uninstall: $INSTALL_DIR/uninstall.sh"
echo ""
echo "⚠️  NOTE: If 'spacetime-simulator' command not found, run:"
echo "   source ~/.bashrc"
echo ""
echo "========================================================================"
