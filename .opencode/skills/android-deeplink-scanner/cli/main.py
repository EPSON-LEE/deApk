#!/usr/bin/env python3
"""
Android Deep Link Scanner - CLI
Unified command-line interface for scanning
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from core import AndroidDeepLinkScanner, ConfigManager, ConfigError


def check_dependencies():
    """Check if required tools are available"""
    import shutil
    
    tools = ['adb', 'jadx']
    missing = []
    
    for tool in tools:
        if not shutil.which(tool):
            missing.append(tool)
    
    if missing:
        print(f"❌ Missing required tools: {', '.join(missing)}")
        print("Please install:")
        for tool in missing:
            if tool == 'adb':
                print("  - adb: Android SDK Platform Tools")
            elif tool == 'jadx':
                print("  - jadx: https://github.com/skylot/jadx")
        return False
    
    return True


def check_adb_device():
    """Check if ADB device is connected"""
    import subprocess
    
    try:
        result = subprocess.run(
            'adb devices',
            shell=True,
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if 'device' not in result.stdout.lower():
            print("❌ No Android device connected via ADB")
            print("Please enable USB debugging and connect your device")
            return False
        
        return True
    except Exception as e:
        print(f"❌ ADB error: {e}")
        return False


def cmd_scan(args):
    """Handle scan command"""
    if not check_dependencies():
        return 1
    
    if not check_adb_device():
        return 1
    
    print(f"\n{'=' * 60}")
    print(f"🔍 Android Deep Link Vulnerability Scanner")
    print(f"{'=' * 60}")
    print(f"Vendor: {args.vendor}")
    print(f"Base Directory: {args.base_dir}")
    print(f"Resume: {'Yes' if args.resume else 'No'}")
    print(f"{'=' * 60}\n")
    
    try:
        scanner = AndroidDeepLinkScanner(
            vendor=args.vendor,
            base_dir=args.base_dir
        )
        
        result = scanner.scan(resume=args.resume)
        
        print(f"\n{'=' * 60}")
        print(f"📊 Scan Summary")
        print(f"{'=' * 60}")
        print(f"Total Scanned: {result['total_scanned']}")
        print(f"Vulnerabilities: {len(result['vulnerabilities'])}")
        print(f"Safe: {result['safe_count']}")
        print(f"Skipped: {result['skipped_count']}")
        print(f"\nReports generated in: {scanner.reports_dir}")
        print(f"{'=' * 60}\n")
        
        return 0
        
    except ConfigError as e:
        print(f"❌ Configuration error: {e}")
        return 1
    except Exception as e:
        print(f"❌ Scan error: {e}")
        return 1


def cmd_list_vendors(args):
    """Handle list-vendors command"""
    config = ConfigManager()
    vendors = config.vendors_config.get('vendors', {})
    
    print("\nAvailable Vendors:")
    print("=" * 40)
    
    for vendor_id, vendor_config in vendors.items():
        name = vendor_config.get('name', vendor_id)
        print(f"\n{vendor_id}:")
        print(f"  Name: {name}")
        print(f"  Filter patterns: {len(vendor_config.get('filter_patterns', []))}")
    
    print("\n" + "=" * 40 + "\n")


def cmd_check_env(args):
    """Check environment and dependencies"""
    print("\nEnvironment Check:")
    print("=" * 40)
    
    deps_ok = check_dependencies()
    adb_ok = check_adb_device() if deps_ok else False
    
    print("\n" + "=" * 40)
    
    if deps_ok and adb_ok:
        print("✅ All checks passed! Ready to scan.\n")
        return 0
    else:
        print("❌ Some checks failed. Please fix issues above.\n")
        return 1


def main():
    parser = argparse.ArgumentParser(
        description='Android Deep Link Vulnerability Scanner',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Scan OPPO system apps
  %(prog)s scan oppo
  
  # Scan Xiaomi with custom base directory
  %(prog)s scan xiaomi --base-dir ./custom
  
  # Resume previous scan
  %(prog)s scan huawei --resume
  
  # List available vendors
  %(prog)s list-vendors
  
  # Check environment
  %(prog)s check-env
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Scan command
    scan_parser = subparsers.add_parser('scan', help='Scan for vulnerabilities')
    scan_parser.add_argument(
        'vendor',
        choices=['huawei', 'oppo', 'xiaomi', 'honor', 'vivo'],
        help='Vendor to scan'
    )
    scan_parser.add_argument(
        '--base-dir',
        default='.',
        help='Base directory for working files (default: current directory)'
    )
    scan_parser.add_argument(
        '--resume',
        action='store_true',
        help='Resume from previous scan state'
    )
    scan_parser.set_defaults(func=cmd_scan)
    
    # List vendors command
    list_parser = subparsers.add_parser(
        'list-vendors',
        help='List available vendors'
    )
    list_parser.set_defaults(func=cmd_list_vendors)
    
    # Check environment command
    check_parser = subparsers.add_parser(
        'check-env',
        help='Check environment and dependencies'
    )
    check_parser.set_defaults(func=cmd_check_env)
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    return args.func(args)


if __name__ == '__main__':
    sys.exit(main())
