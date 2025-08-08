"""
Archive Manager - The Core Brain of 4rchive

This module contains the main ArchiveManager class that coordinates all archiving operations.
Think of it as the "conductor" that tells all the other parts what to do.

Key Concepts:
- ArchiveManager: Main class that handles all archive operations
- Format Detection: Automatically detects what type of archive we're dealing with
- Progress Tracking: Keeps track of extraction progress for the UI
- Error Handling: Gracefully handles problems during archiving
"""

import os
import zipfile
import tarfile
import py7zr
import rarfile
from pathlib import Path
from typing import List, Dict, Optional, Callable
from dataclasses import dataclass
from enum import Enum

# Why use dataclass? It automatically creates __init__, __repr__, etc.
# Why use Enum? It prevents typos and makes code more readable
class ArchiveFormat(Enum):
    """Supported archive formats"""
    ZIP = "zip"
    TAR = "tar"
    TAR_GZ = "tar.gz"
    TAR_BZ2 = "tar.bz2"
    SEVEN_ZIP = "7z"
    RAR = "rar"
    UNKNOWN = "unknown"

@dataclass
class ArchiveInfo:
    """Information about an archive file"""
    path: Path
    format: ArchiveFormat
    size: int
    file_count: int
    is_encrypted: bool
    
    def __post_init__(self):
        """This runs after __init__ to validate data"""
        if not self.path.exists():
            raise FileNotFoundError(f"Archive not found: {self.path}")

class ArchiveManager:
    """
    Main class for handling archive operations
    
    This class is responsible for:
    1. Detecting archive formats
    2. Extracting archives
    3. Creating archives
    4. Listing archive contents
    5. Managing progress callbacks
    """
    
    def __init__(self):
        """Initialize the archive manager"""
        # Dictionary mapping file extensions to formats
        # Why use a dict? Fast lookups and easy to maintain
        self.format_extensions = {
            '.zip': ArchiveFormat.ZIP,
            '.tar': ArchiveFormat.TAR,
            '.tar.gz': ArchiveFormat.TAR_GZ,
            '.tgz': ArchiveFormat.TAR_GZ,
            '.tar.bz2': ArchiveFormat.TAR_BZ2,
            '.tbz2': ArchiveFormat.TAR_BZ2,
            '.7z': ArchiveFormat.SEVEN_ZIP,
            '.rar': ArchiveFormat.RAR,
        }
        
        # Progress callback - will be set by UI
        self.progress_callback: Optional[Callable[[str, float], None]] = None
    
    def detect_format(self, file_path: Path) -> ArchiveFormat:
        """
        Detect the format of an archive file
        
        Args:
            file_path: Path to the archive file
            
        Returns:
            ArchiveFormat enum value
            
        Why this method?
        - We need to know what type of archive we're dealing with
        - Different formats need different handling
        - File extension is the most reliable way to detect format
        """
        # Convert to string and get the suffix (extension)
        file_str = str(file_path).lower()
        
        # Check for multi-part extensions first (like .tar.gz)
        for ext in ['.tar.gz', '.tar.bz2']:
            if file_str.endswith(ext):
                return self.format_extensions[ext]
        
        # Check for single extensions
        for ext, format_type in self.format_extensions.items():
            if file_str.endswith(ext):
                return format_type
        
        return ArchiveFormat.UNKNOWN
    
    def get_archive_info(self, file_path: Path) -> ArchiveInfo:
        """
        Get detailed information about an archive
        
        Args:
            file_path: Path to the archive file
            
        Returns:
            ArchiveInfo object with archive details
            
        Why this method?
        - UI needs to show archive details before extraction
        - Helps users understand what they're extracting
        - Useful for progress estimation
        """
        if not file_path.exists():
            raise FileNotFoundError(f"Archive not found: {file_path}")
        
        format_type = self.detect_format(file_path)
        size = file_path.stat().st_size
        
        # Count files and check if encrypted
        file_count = 0
        is_encrypted = False
        
        try:
            if format_type == ArchiveFormat.ZIP:
                with zipfile.ZipFile(file_path, 'r') as zf:
                    file_count = len(zf.namelist())
                    # Check if any file is encrypted
                    is_encrypted = any(info.flag_bits & 0x1 for info in zf.filelist)
            
            elif format_type in [ArchiveFormat.TAR, ArchiveFormat.TAR_GZ, ArchiveFormat.TAR_BZ2]:
                mode = 'r'
                if format_type == ArchiveFormat.TAR_GZ:
                    mode = 'r:gz'
                elif format_type == ArchiveFormat.TAR_BZ2:
                    mode = 'r:bz2'
                
                with tarfile.open(file_path, mode) as tf:
                    file_count = len(tf.getnames())
            
            elif format_type == ArchiveFormat.SEVEN_ZIP:
                with py7zr.SevenZipFile(file_path, 'r') as sz:
                    file_count = len(sz.getnames())
                    # 7z encryption is handled differently
                    is_encrypted = sz.password is not None
            
            elif format_type == ArchiveFormat.RAR:
                with rarfile.RarFile(file_path, 'r') as rf:
                    file_count = len(rf.namelist())
                    # RAR encryption check
                    is_encrypted = any(info.is_encrypted for info in rf.infolist())
        
        except Exception as e:
            # If we can't read the archive, it might be corrupted or encrypted
            is_encrypted = True
            file_count = 0
        
        return ArchiveInfo(
            path=file_path,
            format=format_type,
            size=size,
            file_count=file_count,
            is_encrypted=is_encrypted
        )
    
    def extract_archive(self, archive_path: Path, extract_to: Path) -> bool:
        """
        Extract an archive to a specified directory
        
        Args:
            archive_path: Path to the archive file
            extract_to: Directory to extract to
            
        Returns:
            True if successful, False otherwise
            
        Why this method?
        - This is the main functionality users want
        - Handles different formats automatically
        - Provides progress updates to UI
        """
        try:
            # Create extraction directory if it doesn't exist
            extract_to.mkdir(parents=True, exist_ok=True)
            
            # Get archive info for progress tracking
            info = self.get_archive_info(archive_path)
            format_type = info.format
            
            # Update progress
            if self.progress_callback:
                self.progress_callback(f"Starting extraction of {archive_path.name}", 0.0)
            
            success = False
            
            if format_type == ArchiveFormat.ZIP:
                success = self._extract_zip(archive_path, extract_to)
            elif format_type in [ArchiveFormat.TAR, ArchiveFormat.TAR_GZ, ArchiveFormat.TAR_BZ2]:
                success = self._extract_tar(archive_path, extract_to, format_type)
            elif format_type == ArchiveFormat.SEVEN_ZIP:
                success = self._extract_7z(archive_path, extract_to)
            elif format_type == ArchiveFormat.RAR:
                success = self._extract_rar(archive_path, extract_to)
            else:
                raise ValueError(f"Unsupported format: {format_type}")
            
            if success and self.progress_callback:
                self.progress_callback("Extraction completed successfully!", 100.0)
            
            return success
            
        except Exception as e:
            if self.progress_callback:
                self.progress_callback(f"Error: {str(e)}", -1.0)
            return False
    
    def _extract_zip(self, archive_path: Path, extract_to: Path) -> bool:
        """Extract ZIP archive with progress tracking"""
        try:
            with zipfile.ZipFile(archive_path, 'r') as zf:
                file_list = zf.namelist()
                total_files = len(file_list)
                
                for index, file_name in enumerate(file_list):
                    # Extract the file
                    zf.extract(file_name, extract_to)
                    
                    # Update progress
                    if self.progress_callback:
                        progress = (index + 1) / total_files * 100
                        self.progress_callback(f"Extracting: {file_name}", progress)
            
            return True
        except Exception as e:
            print(f"Error extracting ZIP: {e}")
            return False
    
    def _extract_tar(self, archive_path: Path, extract_to: Path, format_type: ArchiveFormat) -> bool:
        """Extract TAR archive with progress tracking"""
        try:
            mode = 'r'
            if format_type == ArchiveFormat.TAR_GZ:
                mode = 'r:gz'
            elif format_type == ArchiveFormat.TAR_BZ2:
                mode = 'r:bz2'
            
            with tarfile.open(archive_path, mode) as tf:
                members = tf.getmembers()
                total_files = len(members)
                
                for index, member in enumerate(members):
                    tf.extract(member, extract_to)
                    
                    # Update progress
                    if self.progress_callback:
                        progress = (index + 1) / total_files * 100
                        self.progress_callback(f"Extracting: {member.name}", progress)
            
            return True
        except Exception as e:
            print(f"Error extracting TAR: {e}")
            return False
    
    def _extract_7z(self, archive_path: Path, extract_to: Path) -> bool:
        """Extract 7Z archive with progress tracking"""
        try:
            with py7zr.SevenZipFile(archive_path, 'r') as sz:
                file_list = list(sz.getnames())
                total_files = len(file_list)
                
                # Extract all files at once (7z doesn't support individual extraction easily)
                sz.extractall(extract_to)
                
                if self.progress_callback:
                    self.progress_callback("Extracting 7z archive...", 50.0)
                    self.progress_callback("7z extraction completed", 100.0)
            
            return True
        except Exception as e:
            print(f"Error extracting 7Z: {e}")
            return False
    
    def _extract_rar(self, archive_path: Path, extract_to: Path) -> bool:
        """Extract RAR archive with progress tracking"""
        try:
            with rarfile.RarFile(archive_path, 'r') as rf:
                file_list = rf.namelist()
                total_files = len(file_list)
                
                for index, file_name in enumerate(file_list):
                    rf.extract(file_name, extract_to)
                    
                    # Update progress
                    if self.progress_callback:
                        progress = (index + 1) / total_files * 100
                        self.progress_callback(f"Extracting: {file_name}", progress)
            
            return True
        except Exception as e:
            print(f"Error extracting RAR: {e}")
            return False
    
    def list_contents(self, archive_path: Path) -> List[Dict]:
        """
        List the contents of an archive
        
        Args:
            archive_path: Path to the archive file
            
        Returns:
            List of dictionaries with file information
            
        Why this method?
        - Users want to see what's inside before extracting
        - Helps with selective extraction
        - Shows file sizes and dates
        """
        contents = []
        format_type = self.detect_format(archive_path)
        
        try:
            if format_type == ArchiveFormat.ZIP:
                with zipfile.ZipFile(archive_path, 'r') as zf:
                    for info in zf.infolist():
                        contents.append({
                            'name': info.filename,
                            'size': info.file_size,
                            'compressed_size': info.compress_size,
                            'date': info.date_time,
                            'is_dir': info.filename.endswith('/')
                        })
            
            elif format_type in [ArchiveFormat.TAR, ArchiveFormat.TAR_GZ, ArchiveFormat.TAR_BZ2]:
                mode = 'r'
                if format_type == ArchiveFormat.TAR_GZ:
                    mode = 'r:gz'
                elif format_type == ArchiveFormat.TAR_BZ2:
                    mode = 'r:bz2'
                
                with tarfile.open(archive_path, mode) as tf:
                    for member in tf.getmembers():
                        contents.append({
                            'name': member.name,
                            'size': member.size,
                            'compressed_size': member.size,  # TAR doesn't compress by default
                            'date': member.mtime,
                            'is_dir': member.isdir()
                        })
            
            elif format_type == ArchiveFormat.SEVEN_ZIP:
                with py7zr.SevenZipFile(archive_path, 'r') as sz:
                    for name, info in sz.files.items():
                        contents.append({
                            'name': name,
                            'size': info.uncompressed,
                            'compressed_size': info.compressed,
                            'date': info.creationtime,
                            'is_dir': info.is_directory
                        })
            
            elif format_type == ArchiveFormat.RAR:
                with rarfile.RarFile(archive_path, 'r') as rf:
                    for info in rf.infolist():
                        contents.append({
                            'name': info.filename,
                            'size': info.file_size,
                            'compressed_size': info.compress_size,
                            'date': info.date_time,
                            'is_dir': info.is_dir()
                        })
        
        except Exception as e:
            print(f"Error listing contents: {e}")
        
        return contents
    
    def set_progress_callback(self, callback: Callable[[str, float], None]):
        """
        Set a callback function for progress updates
        
        Args:
            callback: Function that takes a message and progress percentage
            
        Why this method?
        - Allows UI to show real-time progress
        - Separates core logic from UI code
        - Makes the system modular and testable
        """
        self.progress_callback = callback
