#!/usr/bin/env python3
"""
4rchive - Modern Unarchiver
Main entry point for the application

This script is the main entry point that:
1. Parses command line arguments
2. Initializes the archive manager and UI
3. Coordinates between core logic and user interface
4. Handles different operation modes (extract, list, info)

Why this structure?
- Single entry point for all operations
- Clean separation of concerns
- Easy to extend with new commands
- Professional command-line interface
"""

import sys
import argparse
from pathlib import Path
from typing import Optional

# Add src directory to Python path so we can import our modules
# Why do this? Python needs to know where to find our custom modules
script_dir = Path(__file__).resolve().parent
sys.path.insert(0, str(script_dir / "src"))

from core.archive_manager import ArchiveManager, ArchiveFormat
from ui.terminal_ui import TerminalUI
from utils.config import config_manager, customize_welcome, set_ascii_art_style, list_ascii_art_styles

def main():
    """
    Main function - the entry point of the application
    
    This function:
    1. Sets up argument parsing
    2. Initializes components
    3. Handles different commands
    4. Manages the overall flow
    """
    
    # Create argument parser for command-line interface
    # Why use argparse? Professional CLI, automatic help, error handling
    parser = argparse.ArgumentParser(
        description="4rchive - Modern Unarchiver",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s extract document.zip
  %(prog)s list archive.rar
  %(prog)s info backup.7z
  %(prog)s --gui
        """
    )
    
    # Add subcommands for different operations
    # Why subcommands? Clean, intuitive interface like git or docker
    subparsers = parser.add_subparsers(
        dest='command',
        help='Available commands'
    )
    
    # Extract command
    extract_parser = subparsers.add_parser(
        'extract',
        help='Extract an archive'
    )
    extract_parser.add_argument(
        'archive',
        help='Path to the archive file'
    )
    extract_parser.add_argument(
        '-o', '--output',
        help='Output directory (default: current directory)'
    )
    extract_parser.add_argument(
        '-y', '--yes',
        action='store_true',
        help='Skip confirmation prompts'
    )
    
    # List command
    list_parser = subparsers.add_parser(
        'list',
        help='List archive contents'
    )
    list_parser.add_argument(
        'archive',
        help='Path to the archive file'
    )
    
    # Info command
    info_parser = subparsers.add_parser(
        'info',
        help='Show archive information'
    )
    info_parser.add_argument(
        'archive',
        help='Path to the archive file'
    )
    
    # Config command
    config_parser = subparsers.add_parser(
        'config',
        help='Configure 4rchive settings'
    )
    config_parser.add_argument(
        '--show',
        action='store_true',
        help='Show current configuration'
    )
    config_parser.add_argument(
        '--ascii-style',
        choices=['default', 'minimal', 'geometric', 'simple', 'books', 'none'],
        help='Set ASCII art style'
    )
    config_parser.add_argument(
        '--author',
        help='Set your name as author'
    )
    config_parser.add_argument(
        '--tagline',
        help='Set custom tagline'
    )
    config_parser.add_argument(
        '--show-author',
        action='store_true',
        help='Show author in welcome message'
    )
    config_parser.add_argument(
        '--hide-author',
        action='store_true',
        help='Hide author from welcome message'
    )
    config_parser.add_argument(
        '--show-version',
        action='store_true',
        help='Show version in welcome message'
    )
    config_parser.add_argument(
        '--hide-version',
        action='store_true',
        help='Hide version from welcome message'
    )
    
    # GUI option
    parser.add_argument(
        '--gui',
        action='store_true',
        help='Launch GUI mode (coming soon)'
    )
    
    # Parse command line arguments
    args = parser.parse_args()
    
    # Handle GUI mode (placeholder for now)
    if args.gui:
        print("GUI mode coming soon! For now, use the terminal interface.")
        print("Example: python main.py extract archive.zip")
        return
    
    # If no command specified, show help
    if not args.command:
        parser.print_help()
        return
    
    # Initialize components
    # Why initialize here? Sets up everything we need for all operations
    archive_manager = ArchiveManager()
    ui = TerminalUI()
    
    # Connect progress callback
    # Why connect here? Allows UI to show progress for all operations
    archive_manager.set_progress_callback(ui.create_progress_callback())
    
    # Show welcome message
    ui.show_welcome()
    
    # Handle different commands
    try:
        if args.command == 'extract':
            handle_extract(args, archive_manager, ui)
        elif args.command == 'list':
            handle_list(args, archive_manager, ui)
        elif args.command == 'info':
            handle_info(args, archive_manager, ui)
        elif args.command == 'config':
            handle_config(args, ui)
        else:
            ui.show_error(f"Unknown command: {args.command}")
            parser.print_help()
    
    except KeyboardInterrupt:
        # Handle Ctrl+C gracefully
        ui.show_warning("Operation cancelled by user")
        sys.exit(1)
    
    except Exception as e:
        # Handle unexpected errors
        ui.show_error(f"Unexpected error: {str(e)}")
        sys.exit(1)

def handle_extract(args, archive_manager: ArchiveManager, ui: TerminalUI):
    """
    Handle the extract command
    
    Args:
        args: Parsed command line arguments
        archive_manager: Archive manager instance
        ui: Terminal UI instance
        
    Why this function?
    - Separates extract logic from main function
    - Makes code more organized and testable
    - Handles all extract-specific operations
    """
    
    # Convert archive path to Path object
    # Why Path? Better than string for file operations
    archive_path = Path(args.archive)
    
    # Validate archive file exists
    if not archive_path.exists():
        ui.show_error(f"Archive not found: {archive_path}")
        return
    
    # Detect archive format
    format_type = archive_manager.detect_format(archive_path)
    if format_type == ArchiveFormat.UNKNOWN:
        ui.show_error(f"Unsupported archive format: {archive_path}")
        return
    
    # Get archive information
    try:
        info = archive_manager.get_archive_info(archive_path)
        ui.show_archive_info(archive_path, {
            'format': format_type.value,
            'size': info.size,
            'file_count': info.file_count,
            'is_encrypted': info.is_encrypted
        })
    except Exception as e:
        ui.show_error(f"Could not read archive: {e}")
        return
    
    # Determine output directory
    if args.output:
        output_path = Path(args.output)
    else:
        # Default: extract to directory with same name as archive
        output_path = archive_path.parent / archive_path.stem
    
    # Get extraction path from user (unless --yes flag)
    if not args.yes:
        output_path = ui.get_extraction_path(output_path)
        
        # Confirm extraction
        if not ui.confirm_extraction(archive_path, output_path):
            ui.show_warning("Extraction cancelled")
            return
    
    # Perform extraction
    ui.console.print(f"[blue]📦 Extracting {archive_path.name} to {output_path}[/blue]")
    
    success = archive_manager.extract_archive(archive_path, output_path)
    
    if success:
        ui.show_success(f"Successfully extracted to {output_path}")
    else:
        ui.show_error("Extraction failed")

def handle_list(args, archive_manager: ArchiveManager, ui: TerminalUI):
    """
    Handle the list command
    
    Args:
        args: Parsed command line arguments
        archive_manager: Archive manager instance
        ui: Terminal UI instance
        
    Why this function?
    - Shows archive contents without extracting
    - Helps users understand what's inside
    - Useful for large archives
    """
    
    # Convert archive path to Path object
    archive_path = Path(args.archive)
    
    # Validate archive file exists
    if not archive_path.exists():
        ui.show_error(f"Archive not found: {archive_path}")
        return
    
    # Detect archive format
    format_type = archive_manager.detect_format(archive_path)
    if format_type == ArchiveFormat.UNKNOWN:
        ui.show_error(f"Unsupported archive format: {archive_path}")
        return
    
    # Get archive information
    try:
        info = archive_manager.get_archive_info(archive_path)
        ui.show_archive_info(archive_path, {
            'format': format_type.value,
            'size': info.size,
            'file_count': info.file_count,
            'is_encrypted': info.is_encrypted
        })
    except Exception as e:
        ui.show_error(f"Could not read archive: {e}")
        return
    
    # List contents
    try:
        contents = archive_manager.list_contents(archive_path)
        ui.show_archive_contents(contents)
    except Exception as e:
        ui.show_error(f"Could not list contents: {e}")

def handle_info(args, archive_manager: ArchiveManager, ui: TerminalUI):
    """
    Handle the info command
    
    Args:
        args: Parsed command line arguments
        archive_manager: Archive manager instance
        ui: Terminal UI instance
        
    Why this function?
    - Shows detailed archive information
    - Useful for understanding archive properties
    - Helps with troubleshooting
    """
    
    # Convert archive path to Path object
    archive_path = Path(args.archive)
    
    # Validate archive file exists
    if not archive_path.exists():
        ui.show_error(f"Archive not found: {archive_path}")
        return
    
    # Detect archive format
    format_type = archive_manager.detect_format(archive_path)
    if format_type == ArchiveFormat.UNKNOWN:
        ui.show_error(f"Unsupported archive format: {archive_path}")
        return
    
    # Get and display archive information
    try:
        info = archive_manager.get_archive_info(archive_path)
        ui.show_archive_info(archive_path, {
            'format': format_type.value,
            'size': info.size,
            'file_count': info.file_count,
            'is_encrypted': info.is_encrypted
        })
        
        # Show additional details
        ui.console.print(f"[cyan]📊 Archive Details:[/cyan]")
        ui.console.print(f"  📁 Full Path: {archive_path.absolute()}")
        ui.console.print(f"  📏 File Size: {ui._format_size(info.size)}")
        ui.console.print(f"  📄 File Count: {info.file_count}")
        ui.console.print(f"  🔒 Encrypted: {'Yes' if info.is_encrypted else 'No'}")
        ui.console.print(f"  📊 Format: {format_type.value.upper()}")
        
    except Exception as e:
        ui.show_error(f"Could not read archive: {e}")

def handle_config(args, ui: TerminalUI):
    """
    Handle the config command
    
    Args:
        args: Parsed command line arguments
        ui: Terminal UI instance
        
    Why this function?
    - Allows users to customize their experience
    - Manages configuration settings
    - Provides easy configuration interface
    """
    
    if args.show:
        # Show current configuration
        config_manager.show_config_info()
        return
    
    # Handle ASCII art style
    if args.ascii_style:
        set_ascii_art_style(args.ascii_style)
        ui.show_success(f"ASCII art style set to: {args.ascii_style}")
    
    # Handle author name
    if args.author:
        customize_welcome(author_name=args.author)
        ui.show_success(f"Author set to: {args.author}")
    
    # Handle tagline
    if args.tagline:
        customize_welcome(tagline=args.tagline)
        ui.show_success(f"Tagline set to: {args.tagline}")
    
    # Handle show/hide author
    if args.show_author:
        customize_welcome(show_author=True)
        ui.show_success("Author will now be shown in welcome message")
    elif args.hide_author:
        customize_welcome(show_author=False)
        ui.show_success("Author will now be hidden from welcome message")
    
    # Handle show/hide version
    if args.show_version:
        customize_welcome(show_version=True)
        ui.show_success("Version will now be shown in welcome message")
    elif args.hide_version:
        customize_welcome(show_version=False)
        ui.show_success("Version will now be hidden from welcome message")
    
    # If no specific action was taken, show help
    if not any([args.ascii_style, args.author, args.tagline, 
                args.show_author, args.hide_author, args.show_version, args.hide_version]):
        ui.console.print("📋 Configuration Options:")
        ui.console.print("  • 4rchive config --show                    # Show current config")
        ui.console.print("  • 4rchive config --ascii-style <style>     # Set ASCII art style")
        ui.console.print("  • 4rchive config --author 'Your Name'      # Set author name")
        ui.console.print("  • 4rchive config --tagline 'Custom Tag'    # Set custom tagline")
        ui.console.print("  • 4rchive config --show-author            # Show author in welcome")
        ui.console.print("  • 4rchive config --hide-author            # Hide author from welcome")
        ui.console.print("  • 4rchive config --show-version           # Show version in welcome")
        ui.console.print("  • 4rchive config --hide-version           # Hide version from welcome")
        ui.console.print()
        ui.console.print("🎨 Available ASCII art styles:")
        for style in list_ascii_art_styles():
            ui.console.print(f"  • {style}")

def show_help():
    """
    Show comprehensive help information
    
    Why this function?
    - Provides detailed usage information
    - Shows examples and tips
    - Helps users understand the application
    """
    
    ui = TerminalUI()
    ui.show_help()

if __name__ == "__main__":
    # This ensures the script only runs when executed directly
    # Why this check? Prevents code from running when imported as a module
    main()
