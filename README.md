# 4rchive - Modern Unarchiver

A beautiful, lightweight, and accessible unarchiver for modern systems. 4rchive combines the power of 7zip with a stunning terminal interface and intuitive GUI, making archive management both powerful and pleasant.

## ✨ Features

- **🎨 Beautiful Terminal UI**: Rich text formatting, progress bars, and intuitive navigation
- **🖥️ Modern GUI**: Clean, accessible interface for desktop users
- **📦 Multi-format Support**: Extract from ZIP, RAR, 7Z, TAR, GZ, BZ2, and more
- **⚡ Lightweight**: Minimal resource usage compared to bloated alternatives
- **🔧 Cross-platform**: Works on Linux, macOS, and Windows
- **♿ Accessible**: Designed with accessibility in mind
- **🚀 Fast**: Optimized extraction algorithms

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/4rchive.git
cd 4rchive

# Install dependencies
pip install -r requirements.txt

# Run the application
python main.py
```

### Usage

#### Terminal Mode
```bash
# Extract an archive
python main.py extract archive.zip

# List contents
python main.py list archive.zip

# Create archive
python main.py create output.zip file1.txt file2.txt
```

#### GUI Mode
```bash
python main.py --gui
```

## 📁 Project Structure

```
4rchive/
├── src/
│   ├── core/           # Core archiving functionality
│   ├── ui/             # Terminal and GUI interfaces
│   ├── utils/          # Utility functions
│   └── formats/        # Format-specific handlers
├── tests/              # Test suite
├── docs/               # Documentation
├── assets/             # Icons and resources
└── main.py             # Main entry point
```

## 🛠️ Development

### Dependencies

- Python 3.8+
- rich (for terminal UI)
- tkinter (for GUI)
- py7zr (for 7z support)
- zipfile (built-in)
- tarfile (built-in)

### Running Tests

```bash
python -m pytest tests/
```

## 📄 License

MIT License - see LICENSE file for details.

## 🤝 Contributing

Contributions are welcome! Please read CONTRIBUTING.md for guidelines.

---

Made with ❤️ for a better archiving experience
