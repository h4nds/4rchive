"""
Configuration System for 4rchive

This module handles user configuration and customization options:
- Welcome message customization
- ASCII art selection
- Color schemes
- Personal branding

Why this module?
- Allows users to personalize their experience
- Centralized configuration management
- Easy to extend with new customization options
- Provides default values while allowing overrides
"""

import json
import os
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict

@dataclass
class WelcomeConfig:
    """Configuration for the welcome message and display"""
    
    # ASCII art options
    ascii_art: str = """
    ╔══════════════════════════════════════════════════════════════╗
    ║                                                              ║
    ║     ███████╗██████╗  ██████╗██╗  ██╗██╗   ██╗███████╗      ║
    ║     ██╔════╝██╔══██╗██╔════╝██║  ██║██║   ██║██╔════╝      ║
    ║     █████╗  ██████╔╝██║     ███████║██║   ██║█████╗        ║
    ║     ██╔══╝  ██╔══██╗██║     ██╔══██║██║   ██║██╔══╝        ║
    ║     ██║     ██║  ██║╚██████╗██║  ██║╚██████╔╝███████╗      ║
    ║     ╚═╝     ╚═╝  ╚═╝ ╚═════╝╚═╝  ╚═╝ ╚═════╝ ╚══════╝      ║
    ║                                                              ║
    ╚══════════════════════════════════════════════════════════════╝
    """
    
    # Alternative ASCII art options
    ascii_art_options: Dict[str, str] = None
    
    # Welcome message customization
    app_name: str = "4rchive"
    tagline: str = "Modern Unarchiver"
    subtitle: str = "Beautiful, fast, and accessible archive management"
    
    # Personal branding
    author_name: str = "Your Name"
    version: str = "1.0.0"
    website: str = "https://github.com/yourusername/4rchive"
    
    # Color scheme
    primary_color: str = "cyan"
    accent_color: str = "blue"
    success_color: str = "green"
    warning_color: str = "yellow"
    error_color: str = "red"
    
    # Display options
    show_ascii_art: bool = True
    show_version: bool = True
    show_author: bool = False
    show_website: bool = False
    
    def __post_init__(self):
        """Initialize default ASCII art options if not provided"""
        if self.ascii_art_options is None:
            self.ascii_art_options = {
                "default": self.ascii_art,
                "minimal": """
    ╔══════════════════════════════════════════════════════════════╗
    ║                    🎒 4rchive v1.0.0                        ║
    ║              Modern Unarchiver for Everyone                 ║
    ╚══════════════════════════════════════════════════════════════╝
                """,
                "geometric": """
    ┌──────────────────────────────────────────────────────────────┐
    │  ███████╗██████╗  ██████╗██╗  ██╗██╗   ██╗███████╗        │
    │  ██╔════╝██╔══██╗██╔════╝██║  ██║██║   ██║██╔════╝        │
    │  █████╗  ██████╔╝██║     ███████║██║   ██║█████╗          │
    │  ██╔══╝  ██╔══██╗██║     ██╔══██║██║   ██║██╔══╝          │
    │  ██║     ██║  ██║╚██████╗██║  ██║╚██████╔╝███████╗        │
    │  ╚═╝     ╚═╝  ╚═╝ ╚═════╝╚═╝  ╚═╝ ╚═════╝ ╚══════╝        │
    └──────────────────────────────────────────────────────────────┘
                """,
                "simple": """
    ╭──────────────────────────────────────────────────────────────╮
    │                    🎒 4rchive                               │
    │              Modern Unarchiver                               │
    ╰──────────────────────────────────────────────────────────────╯
                """,
                "books": """
        .--.                   .---.
       .---|__|           .-.     |~~~|
    .--|===|--|_          |_|     |~~~|--.
    |  |===|  |'\     .---!~|  .--|   |--|
    |%%|   |  |.'\    |===| |--|%%|   |  |
    |%%|   |  |\.'\   |   | |__|  |   |  |
    |  |   |  | \  \  |===| |==|  |   |  |
    |  |   |__|  \.'\ |   |_|__|  |~~~|__|
    |  |===|--|   \.'\|===|~|--|%%|~~~|--|
    ^--^---'--^    `-'`---^-^--^--^---'--' rw - 4rchive
                """,
                "none": ""
            }

@dataclass
class AppConfig:
    """Main application configuration"""
    
    # Welcome configuration
    welcome: WelcomeConfig = None
    
    # Application settings
    default_extract_path: str = "."
    confirm_extractions: bool = True
    show_progress: bool = True
    verbose_output: bool = False
    
    # File handling
    overwrite_existing: bool = False
    create_backups: bool = False
    max_file_size: int = 0  # 0 = no limit
    
    def __post_init__(self):
        """Initialize default welcome config if not provided"""
        if self.welcome is None:
            self.welcome = WelcomeConfig()

class ConfigManager:
    """
    Manages application configuration
    
    This class handles:
    - Loading/saving configuration files
    - Providing default values
    - User customization
    - Configuration validation
    """
    
    def __init__(self, config_dir: Optional[Path] = None):
        """
        Initialize configuration manager
        
        Args:
            config_dir: Directory to store configuration files
        """
        if config_dir is None:
            # Use ~/.config/4rchive as default config directory
            self.config_dir = Path.home() / ".config" / "4rchive"
        else:
            self.config_dir = Path(config_dir)
        
        self.config_file = self.config_dir / "config.json"
        self.config = AppConfig()
        
        # Load configuration
        self.load_config()
    
    def load_config(self):
        """Load configuration from file or create default"""
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r') as f:
                    data = json.load(f)
                
                # Update configuration with loaded data
                self._update_config_from_dict(data)
                print(f"✅ Loaded configuration from {self.config_file}")
            else:
                # Create default configuration
                self.save_config()
                print(f"✅ Created default configuration at {self.config_file}")
        
        except Exception as e:
            print(f"⚠️ Warning: Could not load configuration: {e}")
            print("Using default configuration")
    
    def save_config(self):
        """Save current configuration to file"""
        try:
            # Create config directory if it doesn't exist
            self.config_dir.mkdir(parents=True, exist_ok=True)
            
            # Convert configuration to dictionary
            config_dict = self._config_to_dict()
            
            # Save to file
            with open(self.config_file, 'w') as f:
                json.dump(config_dict, f, indent=2)
            
            print(f"✅ Configuration saved to {self.config_file}")
        
        except Exception as e:
            print(f"❌ Error saving configuration: {e}")
    
    def _config_to_dict(self) -> Dict[str, Any]:
        """Convert configuration to dictionary"""
        config_dict = asdict(self.config)
        
        # Handle nested dataclasses
        if self.config.welcome:
            config_dict['welcome'] = asdict(self.config.welcome)
        
        return config_dict
    
    def _update_config_from_dict(self, data: Dict[str, Any]):
        """Update configuration from dictionary"""
        # Update welcome configuration
        if 'welcome' in data and self.config.welcome:
            welcome_data = data['welcome']
            for key, value in welcome_data.items():
                if hasattr(self.config.welcome, key):
                    setattr(self.config.welcome, key, value)
        
        # Update main configuration
        for key, value in data.items():
            if key != 'welcome' and hasattr(self.config, key):
                setattr(self.config, key, value)
    
    def get_welcome_config(self) -> WelcomeConfig:
        """Get welcome configuration"""
        return self.config.welcome
    
    def get_ascii_art(self, style: str = "default") -> str:
        """
        Get ASCII art for specified style
        
        Args:
            style: ASCII art style name
            
        Returns:
            ASCII art string
        """
        if not self.config.welcome.show_ascii_art:
            return ""
        
        welcome_config = self.config.welcome
        if style in welcome_config.ascii_art_options:
            return welcome_config.ascii_art_options[style]
        else:
            return welcome_config.ascii_art_options.get("default", "")
    
    def set_ascii_art_style(self, style: str):
        """
        Set ASCII art style
        
        Args:
            style: Style name from available options
        """
        # Update the ascii_art_options to include any new styles
        self._update_ascii_art_options()
        
        if style in self.config.welcome.ascii_art_options:
            self.config.welcome.ascii_art = self.config.welcome.ascii_art_options[style]
            self.save_config()
        else:
            print(f"⚠️ Unknown ASCII art style: {style}")
            print(f"Available styles: {list(self.config.welcome.ascii_art_options.keys())}")
    
    def _update_ascii_art_options(self):
        """Update ASCII art options to include any new styles"""
        # Get the default options from WelcomeConfig
        default_config = WelcomeConfig()
        
        # Update existing options with any new ones
        for key, value in default_config.ascii_art_options.items():
            if key not in self.config.welcome.ascii_art_options:
                self.config.welcome.ascii_art_options[key] = value
    
    def customize_welcome(self, **kwargs):
        """
        Customize welcome message
        
        Args:
            **kwargs: Configuration options to update
        """
        for key, value in kwargs.items():
            if hasattr(self.config.welcome, key):
                setattr(self.config.welcome, key, value)
            else:
                print(f"⚠️ Unknown welcome configuration option: {key}")
        
        self.save_config()
    
    def list_ascii_art_styles(self) -> List[str]:
        """List available ASCII art styles"""
        return list(self.config.welcome.ascii_art_options.keys())
    
    def show_config_info(self):
        """Display current configuration information"""
        print("📋 Current Configuration:")
        print(f"  📁 Config file: {self.config_file}")
        print(f"  🎨 ASCII art style: {self.config.welcome.ascii_art[:50]}...")
        print(f"  📱 App name: {self.config.welcome.app_name}")
        print(f"  🏷️ Tagline: {self.config.welcome.tagline}")
        print(f"  👤 Author: {self.config.welcome.author_name}")
        print(f"  🔢 Version: {self.config.welcome.version}")

# Global configuration instance
config_manager = ConfigManager()

def get_config() -> AppConfig:
    """Get global configuration instance"""
    return config_manager.config

def get_welcome_config() -> WelcomeConfig:
    """Get welcome configuration"""
    return config_manager.get_welcome_config()

def customize_welcome(**kwargs):
    """Customize welcome message"""
    config_manager.customize_welcome(**kwargs)

def set_ascii_art_style(style: str):
    """Set ASCII art style"""
    config_manager.set_ascii_art_style(style)

def list_ascii_art_styles() -> List[str]:
    """List available ASCII art styles"""
    return config_manager.list_ascii_art_styles()
