"""
Report Generator for Android Deep Link Scanner
Generates JSON, HTML, and Markdown reports
"""

import json
import os
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional


class ReportGenerator:
    """Generates scan reports in multiple formats"""
    
    def __init__(self, reports_dir: Path):
        self.reports_dir = Path(reports_dir)
        self.reports_dir.mkdir(parents=True, exist_ok=True)
    
    def generate_json(self, scan_result: Dict, filename: str = "scan_report.json") -> Path:
        """Generate JSON report"""
        output_path = self.reports_dir / filename
        
        report = {
            'scan_time': datetime.now().isoformat(),
            'summary': self._create_summary(scan_result),
            'vulnerabilities': scan_result.get('vulnerabilities', []),
            'scanned_packages': scan_result.get('total_scanned', 0),
            'skipped_packages': scan_result.get('skipped_count', 0)
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        return output_path
    
    def generate_html_poc(self, vuln_data: Dict, template_path: Path) -> Path:
        """Generate PoC HTML from template"""
        if not template_path.exists():
            template_path = Path(__file__).parent.parent / 'resources' / 'poc_template.html'
        
        with open(template_path, 'r', encoding='utf-8') as f:
            template = f.read()
        
        replacements = {
            '[PACKAGE_NAME]': vuln_data.get('package', ''),
            '[ACTIVITY_NAME]': vuln_data.get('activity', ''),
            '[PARAMETER_NAME]': vuln_data.get('param', 'url'),
            '[SCHEME_PLACEHOLDER]': vuln_data.get('scheme', ''),
            '[HOST_PLACEHOLDER]': vuln_data.get('host', ''),
            '[PARAM_PLACEHOLDER]': vuln_data.get('param', 'url')
        }
        
        for placeholder, value in replacements.items():
            template = template.replace(placeholder, value)
        
        filename = f"{vuln_data.get('package', 'unknown')}_poc.html"
        output_path = self.reports_dir / filename
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(template)
        
        return output_path
    
    def generate_markdown(self, scan_result: Dict, filename: str = "scan_report.md") -> Path:
        """Generate Markdown report"""
        output_path = self.reports_dir / filename
        
        lines = [
            "# Android Deep Link Vulnerability Scan Report",
            f"",
            f"**Scan Time:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"**Scanned:** {scan_result.get('total_scanned', 0)} packages",
            f"**Vulnerabilities Found:** {len(scan_result.get('vulnerabilities', []))}",
            f"",
            "---",
            f""
        ]
        
        vulns = scan_result.get('vulnerabilities', [])
        if vulns:
            lines.append("## Vulnerabilities")
            lines.append("")
            
            for i, vuln in enumerate(vulns, 1):
                lines.append(f"### {i}. {vuln.get('package', 'Unknown')}")
                lines.append("")
                lines.append(f"- **Status:** {vuln.get('status', 'unknown')}")
                lines.append(f"- **Confidence:** {vuln.get('confidence', 'unknown')}")
                lines.append(f"- **Scheme:** {vuln.get('scheme', 'unknown')}")
                lines.append(f"- **Host:** {vuln.get('host', 'unknown')}")
                
                if 'activity' in vuln:
                    lines.append(f"- **{vuln.get('activity', 'unknown')}")
                
                details = vuln.get('details', [])
                if details:
                    lines.append("- **Details:**")
                    for detail in details:
                        lines.append(f"  - {detail}")
                
                lines.append("")
        
        lines.append("---")
        lines.append("")
        lines.append("## Summary")
        
        summary = self._create_summary(scan_result)
        for key, value in summary.items():
            lines.append(f"- **{key}:** {value}")
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))
        
        return output_path
    
    def _create_summary(self, scan_result: Dict) -> Dict:
        """Create summary statistics"""
        vulnerabilities = scan_result.get('vulnerabilities', [])
        
        return {
            'vulnerable': sum(1 for v in vulnerabilities if v.get('status') == 'vulnerable'),
            'potential': sum(1 for v in vulnerabilities if v.get('status') == 'potential'),
            'safe': scan_result.get('safe_count', 0),
            'skipped': scan_result.get('skipped_count', 0),
            'total': scan_result.get('total_scanned', 0)
        }
    
    def save_state(self, state: Dict, vendor: str) -> Path:
        """Save scan state for resume functionality"""
        state_file = self.reports_dir / f"{vendor}_scan_state.json"
        
        state['last_updated'] = datetime.now().isoformat()
        
        with open(state_file, 'w', encoding='utf-8') as f:
            json.dump(state, f, indent=2, ensure_ascii=False)
        
        return state_file
    
    def load_state(self, vendor: str) -> Optional[Dict]:
        """Load previous scan state"""
        state_file = self.reports_dir / f"{vendor}_scan_state.json"
        
        if not state_file.exists():
            return None
        
        with open(state_file, 'r', encoding='utf-8') as f:
            return json.load(f)
