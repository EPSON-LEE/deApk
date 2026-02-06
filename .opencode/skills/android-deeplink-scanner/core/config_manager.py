"""
Configuration Manager for Android Deep Link Scanner
Handles vendor configs, scanner settings, and tool paths
"""

import json
import os
from pathlib import Path
from typing import Dict, Any, Optional, List


class ConfigManager:
    """Centralized configuration management"""
    
    def __init__(self, config_dir: Optional[Path] = None):
        """
        Initialize configuration manager
        
        Args:
            config_dir: Path to configuration directory (default: ./config)
        """
        if config_dir is None:
            script_dir = Path(__file__).parent.parent
            config_dir = script_dir / "config"
        
        self.config_dir = Path(config_dir)
        self.vendors_config = {}
        self.scanner_config = {}
        self.current_vendor = None
        
        self._load_configs()
    
    def _load_configs(self) -> None:
        """Load all configuration files"""
        try:
            vendors_file = self.config_dir / "vendors.json"
            if vendors_file.exists():
                with open(vendors_file, 'r', encoding='utf-8') as f:
                    self.vendors_config = json.load(f)
            
            scanner_file = self.config_dir / "scanner_config.json"
            if scanner_file.exists():
                with open(scanner_file, 'r', encoding='utf-8') as f:
                    self.scanner_config = json.load(f)
        except Exception as e:
            raise ConfigError(f"Failed to load configuration: {e}")
    
    def get_vendor_config(self, vendor: str) -> Dict[str, Any]:
        """
        Get vendor-specific configuration
        
        Args:
            vendor: Vendor name (huawei, oppo, xiaomi, honor, vivo)
            
        Returns:
            Vendor configuration dictionary
            
        Raises:
            ConfigError: If vendor not found
        """
        vendor_key = vendor.lower()
        if vendor_key not in self.vendors_config.get('vendors', {}):
            available = list(self.vendors_config.get('vendors', {}).keys())
            raise ConfigError(
                f"Unknown vendor: {vendor}. Available: {available}"
            )
        
        self.current_vendor = vendor_key
        return self.vendors_config['vendors'][vendor_key]
    
    def get_scanner_config(self, key_path: Optional[str] = None) -> Any:
        """
        Get scanner configuration
        
        Args:
            key_path: Dot-separated path to config value (e.g., "scanner.batch_size")
                     If None, returns entire scanner config
            
        Returns:
            Configuration value or entire scanner config
        """
        if key_path is None:
            return self.scanner_config
        
        keys = key_path.split('.')
        value = self.scanner_config
        
        for key in keys:
            if not isinstance(value, dict):
                raise ConfigError(f"Invalid key path: {key_path}")
            if key not in value:
                raise ConfigError(f"Configuration key not found: {key}")
            value = value[key]
        
        return value
    
    def get_tool_path(self, tool_name: str) -> str:
        """
        Get tool executable path
        
        Args:
            tool_name: Tool name (adb, jadx, aapt)
            
        Returns:
            Tool executable path
        """
        return self.get_scanner_config(f"tools.{tool_name}")
    
    def get_vendor_directory(self, vendor: str, base_dir: str = ".") -> Path:
        """
        Get vendor-specific working directory
        
        Args:
            vendor: Vendor name
            base_dir: Base directory for vendor folders
            
        Returns:
            Path to vendor directory
        """
        return Path(base_dir) / vendor.lower()
    
    def get_temp_dir(self, vendor: Optional[str] = None, base_dir: str = ".") -> Path:
        """Get temporary directory path"""
        if vendor:
            vendor_dir = self.get_vendor_directory(vendor, base_dir)
            temp_subdir = self.get_scanner_config("scanner.temp_dir").lstrip("./")
            return vendor_dir / temp_subdir
        return Path(self.get_scanner_config("scanner.temp_dir"))
    
    def get_reports_dir(self, vendor: Optional[str] = None, base_dir: str = ".") -> Path:
        """Get reports directory path"""
        if vendor:
            vendor_dir = self.get_vendor_directory(vendor, base_dir)
            reports_subdir = self.get_scanner_config("scanner.reports_dir").lstrip("./")
            return vendor_dir / reports_subdir
        return Path(self.get_scanner_config("scanner.reports_dir"))
    
    def get_apks_dir(self, vendor: Optional[str] = None, base_dir: str = ".") -> Path:
        """Get APKs directory path"""
        if vendor:
            vendor_dir = self.get_vendor_directory(vendor, base_dir)
            apks_subdir = self.get_scanner_config("scanner.apks_dir").lstrip("./")
            return vendor_dir / apks_subdir
        return Path(self.get_scanner_config("scanner.apks_dir"))
    
    def should_skip_package(self, package_name: str) -> bool:
        """
        Check if package should be skipped based on current vendor config
        
        Args:
            package_name: Package name to check
            
        Returns:
            True if package should be skipped
        """
        if not self.current_vendor:
            return False
        
        vendor_config = self.get_vendor_config(self.current_vendor)
        exclude_patterns = vendor_config.get('exclude_patterns', [])
        
        import re
        for pattern in exclude_patterns:
            if re.match(pattern, package_name):
                return True
        
        return False
    
    def should_include_package(self, package_name: str) -> bool:
        """
        Check if package should be included based on current vendor config
        
        Args:
            package_name: Package name to check
            
        Returns:
            True if package should be included
        """
        if not self.current_vendor:
            return True
        
        vendor_config = self.get_vendor_config(self.current_vendor)
        filter_patterns = vendor_config.get('filter_patterns', [])
        
        # If no filter patterns, include all non-skipped packages
        if not filter_patterns:
            return not self.should_skip_package(package_name)
        
        import re
        for pattern in filter_patterns:
            if re.match(pattern, package_name):
                return not self.should_skip_package(package_name)
        
        return False
    
    def get_batch_size(self) -> int:
        """Get configured batch size"""
        return self.get_scanner_config("scanner.batch_size")
    
    def is_resume_enabled(self) -> bool:
        """Check if resume/skip-scanned is enabled"""
        return self.get_scanner_config("state.enable_resume")
    
    def get_state_file_path(self, vendor: Optional[str] = None, base_dir: str = ".") -> Path:
        """Get state file path for resume functionality"""
        if vendor:
            vendor_dir = self.get_vendor_directory(vendor, base_dir)
            return vendor_dir / "scan_state.json"
        return Path(self.get_scanner_config("state.state_file"))


class ConfigError(Exception):
    """Configuration-related errors"""
    pass
