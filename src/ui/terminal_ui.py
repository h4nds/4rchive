"""
Terminal UI - The Beautiful Face of 4chive

This module creates a stunning terminal interface using the 'rich' library.
Think of this as the "face" of our application - what users see and interact with.

Key Features:
- Rich text formatting with colors and styles
- Progress bars and spinners
- Tables for displaying archive contents
- Interactive menus and prompts
- Error handling with beautiful error messages

Why use 'rich'?
- Beautiful colors and formatting
- Progress bars and spinners built-in
- Tables and layouts
- Cross-platform compatibility
- Easy to use and maintain
"""

import sys
from pathlib import Path
from typing import List, Dict, Optional
from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
from rich.panel import Panel
from rich.text import Text
from rich.prompt import Prompt, Confirm
from rich.layout import Layout
from rich.live import Live
from rich.align import Align
from rich.columns import Columns
from rich.syntax import Syntax
import time

# Import our configuration system
from utils.config import get_welcome_config, config_manager

# Create a console instance for output
# Why global? So all functions can use the same console with consistent styling
console = Console()

class TerminalUI:
    """
    Beautiful terminal interface for 4chive
    
    This class handles all terminal interactions:
    - Displaying information
    - Getting user input
    - Showing progress
    - Error handling
    """
    
    def __init__(self):
        """Initialize the terminal UI"""
        self.console = console
        self.current_progress: Optional[Progress] = None
        
        # Define color scheme for consistency
        # Why define colors? Makes the app look professional and consistent
        self.colors = {
            'primary': 'cyan',
            'success': 'green',
            'warning': 'yellow',
            'error': 'red',
            'info': 'blue',
            'muted': 'dim'
        }
    
    def show_welcome(self):
        """
        Display the welcome screen with app branding
        
        Why this method?
        - Creates a professional first impression
        - Shows users what the app does
        - Sets the tone for the user experience
        """
        # Get configuration
        config = get_welcome_config()
        
        # Show ASCII art if enabled
        if config.show_ascii_art:
            ascii_art = config.ascii_art
            if ascii_art.strip():
                self.console.print(ascii_art, style=config.primary_color)
                self.console.print()  # Empty line for spacing
        
        # Create welcome message
        welcome_text = Text()
        welcome_text.append("🎒 ", style=f"bold {config.primary_color}")
        welcome_text.append(config.app_name, style="bold white")
        welcome_text.append(f" - {config.tagline}", style="dim white")
        
        # Add subtitle
        subtitle = Text(config.subtitle, style="dim")
        
        # Add version if enabled
        if config.show_version:
            version_text = Text(f"v{config.version}", style=f"dim {config.accent_color}")
            subtitle = subtitle + Text(" | ", style="dim") + version_text
        
        # Add author if enabled
        if config.show_author:
            author_text = Text(f"by {config.author_name}", style=f"dim {config.accent_color}")
            subtitle = subtitle + Text(" | ", style="dim") + author_text
        
        # Add website if enabled
        if config.show_website:
            website_text = Text(config.website, style=f"dim {config.accent_color}")
            subtitle = subtitle + Text(" | ", style="dim") + website_text
        
        # Create a panel to frame the welcome message
        panel = Panel(
            Align.center(welcome_text + "\n" + subtitle),
            border_style=config.primary_color,
            padding=(1, 2)
        )
        
        self.console.print(panel)
        self.console.print()  # Empty line for spacing
    
    def show_archive_info(self, archive_path: Path, info: Dict):
        """
        Display information about an archive file
        
        Args:
            archive_path: Path to the archive
            info: Archive information dictionary
            
        Why this method?
        - Users want to see archive details before extracting
        - Helps users understand what they're working with
        - Shows file size, format, etc.
        """
        # Create a table to display archive information
        table = Table(title=f"📦 Archive Information: {archive_path.name}")
        table.add_column("Property", style="cyan", no_wrap=True)
        table.add_column("Value", style="white")
        
        # Add information rows
        table.add_row("📁 Path", str(archive_path.absolute()))
        table.add_row("📊 Format", info.get('format', 'Unknown'))
        table.add_row("📏 Size", self._format_size(info.get('size', 0)))
        table.add_row("📄 Files", str(info.get('file_count', 0)))
        table.add_row("🔒 Encrypted", "Yes" if info.get('is_encrypted', False) else "No")
        
        self.console.print(table)
        self.console.print()
    
    def show_archive_contents(self, contents: List[Dict]):
        """
        Display the contents of an archive in a beautiful table
        
        Args:
            contents: List of file information dictionaries
            
        Why this method?
        - Users want to see what's inside before extracting
        - Helps with selective extraction
        - Shows file hierarchy and sizes
        """
        if not contents:
            self.console.print("[yellow]No contents found in archive[/yellow]")
            return
        
        # Create a table for file listing
        table = Table(title="📋 Archive Contents")
        table.add_column("📄 Name", style="cyan", no_wrap=True)
        table.add_column("📏 Size", style="green", justify="right")
        table.add_column("🗜️ Compressed", style="yellow", justify="right")
        table.add_column("📅 Date", style="blue")
        table.add_column("📁 Type", style="magenta")
        
        # Add file rows
        for item in contents:
            name = item.get('name', 'Unknown')
            size = self._format_size(item.get('size', 0))
            compressed = self._format_size(item.get('compressed_size', 0))
            date = self._format_date(item.get('date'))
            file_type = "📁" if item.get('is_dir', False) else "📄"
            
            table.add_row(name, size, compressed, date, file_type)
        
        self.console.print(table)
        self.console.print()
    
    def get_extraction_path(self, default_path: Path) -> Path:
        """
        Get the extraction path from user input
        
        Args:
            default_path: Default extraction directory
            
        Returns:
            Path object for extraction
            
        Why this method?
        - Users need to choose where to extract files
        - Provides a sensible default
        - Validates user input
        """
        self.console.print(f"[cyan]Where would you like to extract the archive?[/cyan]")
        self.console.print(f"[dim]Default: {default_path}[/dim]")
        
        # Get user input with validation
        while True:
            user_input = Prompt.ask(
                "Extraction path",
                default=str(default_path)
            )
            
            try:
                path = Path(user_input)
                
                # Check if path is valid
                if path.exists() and not path.is_dir():
                    self.console.print("[red]Error: Path exists but is not a directory[/red]")
                    continue
                
                return path
                
            except Exception as e:
                self.console.print(f"[red]Error: Invalid path - {e}[/red]")
    
    def confirm_extraction(self, archive_path: Path, extract_to: Path) -> bool:
        """
        Ask user to confirm extraction
        
        Args:
            archive_path: Path to archive
            extract_to: Extraction destination
            
        Returns:
            True if user confirms, False otherwise
            
        Why this method?
        - Prevents accidental extractions
        - Shows user what will happen
        - Gives chance to cancel
        """
        self.console.print()
        self.console.print("[yellow]📋 Extraction Summary:[/yellow]")
        self.console.print(f"  📦 Archive: {archive_path.name}")
        self.console.print(f"  📁 Extract to: {extract_to}")
        self.console.print()
        
        return Confirm.ask("Proceed with extraction?", default=True)
    
    def start_progress(self, description: str):
        """
        Start a progress display
        
        Args:
            description: Description of the operation
            
        Why this method?
        - Shows users that work is happening
        - Prevents users from thinking the app is frozen
        - Provides visual feedback
        """
        # Create a progress bar with multiple columns
        self.current_progress = Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TaskProgressColumn(),
            console=self.console
        )
        
        # Start the progress display
        self.current_progress.start()
        
        # Add the main task
        self.current_progress.add_task(description, total=100)
    
    def update_progress(self, message: str, percentage: float):
        """
        Update the progress display
        
        Args:
            message: Current operation message
            percentage: Progress percentage (0-100)
            
        Why this method?
        - Shows real-time progress
        - Keeps users informed
        - Makes the app feel responsive
        """
        if self.current_progress:
            # Update the task with new message and percentage
            task_id = self.current_progress.task_ids[0]
            self.current_progress.update(
                task_id,
                description=message,
                completed=percentage
            )
    
    def stop_progress(self):
        """
        Stop the progress display
        
        Why this method?
        - Cleans up progress display
        - Prevents display artifacts
        - Prepares for next operation
        """
        if self.current_progress:
            self.current_progress.stop()
            self.current_progress = None
    
    def show_success(self, message: str):
        """
        Display a success message
        
        Args:
            message: Success message to display
            
        Why this method?
        - Confirms successful operations
        - Uses green color for positive feedback
        - Makes users feel good about using the app
        """
        self.console.print(f"[green]✅ {message}[/green]")
    
    def show_error(self, message: str):
        """
        Display an error message
        
        Args:
            message: Error message to display
            
        Why this method?
        - Shows errors clearly
        - Uses red color for negative feedback
        - Helps users understand what went wrong
        """
        self.console.print(f"[red]❌ Error: {message}[/red]")
    
    def show_warning(self, message: str):
        """
        Display a warning message
        
        Args:
            message: Warning message to display
            
        Why this method?
        - Shows warnings without being too alarming
        - Uses yellow color for caution
        - Informs users of potential issues
        """
        self.console.print(f"[yellow]⚠️ Warning: {message}[/yellow]")
    
    def show_help(self):
        """
        Display help information
        
        Why this method?
        - Helps users understand how to use the app
        - Shows available commands
        - Provides examples
        """
        help_text = """
[bold cyan]4chive - Modern Unarchiver[/bold cyan]

[bold]Usage:[/bold]
  python main.py extract <archive>     Extract an archive
  python main.py list <archive>        List archive contents
  python main.py info <archive>        Show archive information
  python main.py --gui                 Launch GUI mode

[bold]Supported Formats:[/bold]
  • ZIP (.zip)
  • RAR (.rar)
  • 7-Zip (.7z)
  • TAR (.tar, .tar.gz, .tar.bz2)

[bold]Examples:[/bold]
  python main.py extract document.zip
  python main.py list archive.rar
  python main.py info backup.7z
        """
        
        panel = Panel(help_text, title="📖 Help", border_style="cyan")
        self.console.print(panel)
    
    def _format_size(self, size_bytes: int) -> str:
        """
        Format file size in human-readable format
        
        Args:
            size_bytes: Size in bytes
            
        Returns:
            Formatted size string (e.g., "1.5 MB")
            
        Why this method?
        - Converts bytes to human-readable format
        - Makes file sizes easier to understand
        - Uses appropriate units (KB, MB, GB)
        """
        if size_bytes == 0:
            return "0 B"
        
        # Define size units
        units = ['B', 'KB', 'MB', 'GB', 'TB']
        unit_index = 0
        
        # Convert to appropriate unit
        size = float(size_bytes)
        while size >= 1024 and unit_index < len(units) - 1:
            size /= 1024
            unit_index += 1
        
        # Format with 1 decimal place
        return f"{size:.1f} {units[unit_index]}"
    
    def _format_date(self, date_info) -> str:
        """
        Format date information
        
        Args:
            date_info: Date information from archive
            
        Returns:
            Formatted date string
            
        Why this method?
        - Converts archive date format to readable format
        - Handles different date formats from different archive types
        - Makes dates easier to read
        """
        if not date_info:
            return "Unknown"
        
        try:
            # Handle different date formats
            if isinstance(date_info, tuple):
                # ZIP format: (year, month, day, hour, minute, second)
                from datetime import datetime
                dt = datetime(*date_info)
                return dt.strftime("%Y-%m-%d %H:%M")
            elif isinstance(date_info, (int, float)):
                # Unix timestamp
                from datetime import datetime
                dt = datetime.fromtimestamp(date_info)
                return dt.strftime("%Y-%m-%d %H:%M")
            else:
                return str(date_info)
        except:
            return "Unknown"
    
    def create_progress_callback(self):
        """
        Create a progress callback function for the archive manager
        
        Returns:
            Callback function for progress updates
            
        Why this method?
        - Connects the core logic to the UI
        - Allows real-time progress updates
        - Maintains separation between logic and UI
        """
        def callback(message: str, percentage: float):
            if percentage < 0:
                # Error occurred
                self.stop_progress()
                self.show_error(message)
            elif percentage == 0:
                # Starting operation
                self.start_progress(message)
            elif percentage == 100:
                # Operation completed
                self.update_progress(message, percentage)
                self.stop_progress()
                self.show_success(message)
            else:
                # Update progress
                self.update_progress(message, percentage)
        
        return callback
