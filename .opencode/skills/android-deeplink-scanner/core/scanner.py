"""
Android Deep Link Scanner - Main Scanner
Orchestrates the complete scanning workflow
"""

import json
import subprocess
import shutil
from pathlib import Path
from typing import Dict, List, Optional

from .config_manager import ConfigManager, ConfigError
from .manifest_parser import ManifestParser
from .taint_analyzer import TaintAnalyzer
from .report_generator import ReportGenerator


class AndroidDeepLinkScanner:
    """Main scanner orchestrating the complete workflow"""
    
    def __init__(self, vendor: str, base_dir: str = "."):
        """
        Initialize scanner
        
        Args:
            vendor: Vendor name (huawei, oppo, xiaomi, honor, vivo)
            base_dir: Base directory for working files
        """
        self.vendor = vendor.lower()
        self.base_dir = Path(base_dir)
        
        self.config = ConfigManager()
        self.config.get_vendor_config(self.vendor)
        
        self.temp_dir = self.config.get_temp_dir(vendor, str(base_dir))
        self.reports_dir = self.config.get_reports_dir(vendor, str(base_dir))
        self.apks_dir = self.config.get_apks_dir(vendor, str(base_dir))
        
        self.manifest_parser = ManifestParser()
        self.taint_analyzer = TaintAnalyzer()
        self.report_generator = ReportGenerator(self.reports_dir)
        
        self._create_directories()
    
    def _create_directories(self) -> None:
        """Create working directories"""
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        self.reports_dir.mkdir(parents=True, exist_ok=True)
        self.apks_dir.mkdir(parents=True, exist_ok=True)
    
    def scan(self, resume: bool = False) -> Dict:
        """
        Execute complete scan workflow
        
        Args:
            resume: Resume from previous scan state
            
        Returns:
            Complete scan result
        """
        result = {
            'vendor': self.vendor,
            'total_scanned': 0,
            'safe_count': 0,
            'vulnerabilities': [],
            'skipped_count': 0,
            'packages': []
        }
        
        packages = self._enumerate_packages()
        if not packages:
            result['details'] = 'No packages found'
            return result
        
        if resume:
            scanned_packages = self._get_scanned_packages()
            packages = [p for p in packages if p not in scanned_packages]
        
        batch_size = self.config.get_batch_size()
        batch_count = 0
        
        for i in range(0, len(packages), batch_size):
            batch = packages[i:i + batch_size]
            batch_count += 1
            
            print(f"\n{'=' * 50}")
            print(f"📦 Batch {batch_count} ({len(batch)} packages)")
            print(f"{'=' * 50}")
            
            batch_results = self._scan_batch(batch)
            result['packages'].extend(batch_results)
            result['total_scanned'] += len(batch_results)
            
            for pkg_result in batch_results:
                if pkg_result['status'] == 'vulnerable':
                    result['vulnerabilities'].append(pkg_result)
                elif pkg_result['status'] == 'safe':
                    result['safe_count'] += 1
                elif 'SKIP' in pkg_result['status']:
                    result['skipped_count'] += 1
            
            self._print_batch_summary(batch_results, batch_count, i + len(batch), len(packages))
            
            if i + batch_size < len(packages):
                if not self._ask_continue():
                    break
        
        self._generate_final_report(result)
        return result
    
    def _enumerate_packages(self) -> List[str]:
        """Enumerate system packages from ADB device"""
        adb = self.config.get_tool_path('adb')
        
        try:
            output = subprocess.run(
                f'{adb} shell pm list packages -s',
                shell=True,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if output.returncode != 0:
                print(f"❌ Failed to enumerate packages: {output.stderr}")
                return []
            
            packages = []
            for line in output.stdout.split('\n'):
                if line.startswith('package:'):
                    pkg = line.replace('package:', '').strip()
                    if self.config.should_include_package(pkg):
                        packages.append(pkg)
            
            print(f"✓ Found {len(packages)} packages to scan")
            return packages
            
        except Exception as e:
            print(f"❌ Error enumerating packages: {e}")
            return []
    
    def _scan_batch(self, packages: List[str]) -> List[Dict]:
        """Scan a batch of packages"""
        results = []
        
        for package in packages:
            result = self._scan_single_package(package)
            results.append(result)
            self._print_package_result(result)
        
        return results
    
    def _scan_single_package(self, package: str) -> Dict:
        """Scan a single package"""
        result = {
            'package': package,
            'status': 'safe',
            'details': []
        }
        
        apk_path = self._pull_apk(package)
        if not apk_path:
            result['status'] = 'SKIP'
            result['details'] = ['Failed to pull APK']
            return result
        
        decompiled = self._decompile_apk(apk_path)
        if not decompiled:
            result['status'] = 'SKIP-ODEX'
            result['details'] = ['Failed to decompile (ODEX optimized)']
            return result
        
        manifest_data = self._analyze_manifest(decompiled)
        
        if not manifest_data.get('schemes'):
            result['status'] = 'SAFE'
            result['details'] = ['No deep link schemes found']
            return result
        
        taint_result = self.taint_analyzer.analyze(decompiled, manifest_data)
        
        result['status'] = taint_result['status']
        result['confidence'] = taint_result.get('confidence', 'low')
        result['details'] = [taint_result.get('details', '')]
        
        if manifest_data.get('activities'):
            result['activity'] = manifest_data['activities'][0]['name']
            result['schemes'] = manifest_data['activities'][0].get('schemes', [])
        
        if result['status'] == 'vulnerable':
            self._generate_poc(result, manifest_data)
        
        return result
    
    def _pull_apk(self, package: str) -> Optional[Path]:
        """Pull APK from device"""
        adb = self.config.get_tool_path('adb')
        
        try:
            output = subprocess.run(
                f'{adb} shell pm path {package}',
                shell=True,
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if output.returncode != 0 or not output.stdout:
                return None
            
            remote_path = output.stdout.replace('package:', '').strip().split('\n')[0]
            local_path = self.apks_dir / f"{package}.apk"
            
            if not local_path.exists():
                subprocess.run(
                    f'{adb} pull "{remote_path}" "{local_path}"',
                    shell=True,
                    capture_output=True,
                    timeout=60
                )
            
            if local_path.exists():
                return local_path
            
            return None
            
        except subprocess.TimeoutExpired:
            print(f"  [TIMEOUT] APK pull timeout")
            return None
        except Exception as e:
            print(f"  [ERROR] APK pull failed: {e}")
            return None
    
    def _decompile_apk(self, apk_path: Path) -> Optional[Path]:
        """Decompile APK using jadx"""
        jadx = self.config.get_tool_path('jadx')
        decompiled_dir = self.temp_dir / 'src'
        
        if decompiled_dir.exists():
            shutil.rmtree(decompiled_dir)
        
        try:
            subprocess.run(
                f'{jadx} -d "{decompiled_dir}" --no-assets "{apk_path}"',
                shell=True,
                capture_output=True,
                timeout=120
            )
            
            if decompiled_dir.exists() and list(decompiled_dir.iterdir()):
                return decompiled_dir
            
            return None
            
        except subprocess.TimeoutExpired:
            print(f"  [TIMEOUT] Decompile timeout")
            return None
        except Exception as e:
            print(f"  [ERROR] Decompile failed: {e}")
            return None
    
    def _analyze_manifest(self, decompiled_dir: Path) -> Dict:
        """Analyze AndroidManifest.xml"""
        manifest_path = decompiled_dir / 'resources' / 'AndroidManifest.xml'
        return self.manifest_parser.parse(manifest_path)
    
    def _generate_poc(self, result: Dict, manifest_data: Dict) -> None:
        """Generate PoC HTML"""
        template_path = Path(__file__).parent.parent / 'resources' / 'poc_template.html'
        
        poc_data = {
            'package': result.get('package', ''),
            'activity': result.get('activity', ''),
            'scheme': result.get('schemes', [''])[0] if result.get('schemes') else '',
            'host': '',
            'param': 'url'
        }
        
        poc_path = self.report_generator.generate_html_poc(poc_data, template_path)
        result['poc_path'] = str(poc_path)
    
    def _get_scanned_packages(self) -> set:
        """Get list of already scanned packages from state"""
        state = self.report_generator.load_state(self.vendor)
        if state:
            return set(state.get('scanned_packages', []))
        return set()
    
    def _print_package_result(self, result: Dict) -> None:
        """Print scan result for single package"""
        status = result['status']
        package = result.get('package', 'Unknown')
        
        if status == 'vulnerable':
            print(f"🔴 [VULNERABLE] {package}")
        elif 'SKIP' in status:
            print(f"⏭️  [{status}] {package}")
        elif status == 'safe':
            print(f"✅ [SAFE] {package}")
        else:
            print(f"🟡 [{status}] {package}")
    
    def _print_batch_summary(self, results: List[Dict], batch_num: int, 
                           completed: int, total: int) -> None:
        """Print batch summary"""
        vuln_count = sum(1 for r in results if r['status'] == 'vulnerable')
        safe_count = sum(1 for r in results if r['status'] == 'safe')
        skip_count = sum(1 for r in results if 'SKIP' in r['status'])
        
        print(f"{'-' * 50}")
        print(f"Batch {batch_num}: Vulnerable={vuln_count} | Safe={safe_count} | Skipped={skip_count}")
        progress_pct = (completed / total) * 100 if total > 0 else 100
        print(f"Progress: {completed} / {total} ({progress_pct:.1f}%)")
        print(f"{'-' * 50}")
    
    def _ask_continue(self) -> bool:
        """Ask user if they want to continue"""
        try:
            user_input = input("\nContinue to next batch? (y/n): ").strip().lower()
            return user_input in ['y', 'yes', '']
        except (EOFError, KeyboardInterrupt):
            return False
    
    def _generate_final_report(self, result: Dict) -> None:
        """Generate final reports"""
        self.report_generator.generate_json(result)
        self.report_generator.generate_markdown(result)
        
        state = {
            'vendor': self.vendor,
            'scanned_packages': [p['package'] for p in result['packages']]
        }
        self.report_generator.save_state(state, self.vendor)
