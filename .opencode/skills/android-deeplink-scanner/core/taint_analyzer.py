"""
Taint Analyzer for Android Deep Link Vulnerabilities
Improved version with cross-file tracking and scope analysis
"""

import re
import json
from pathlib import Path
from typing import Dict, List, Set, Tuple, Optional
from collections import defaultdict


class TaintAnalyzer:
    """Enhanced taint analyzer with variable tracking"""
    
    def __init__(self):
        pass
        
        self.intent_sources = [
            r'getIntent\s*\(\s*\)\s*\.getData\s*\(\s*\)',
            r'getIntent\s*\(\s*\)\s*\.getDataString\s*\(\s*\)',
            r'getIntent\s*\(\s*\)\s*\.getExtras\s*\(\s*\)'
        ]
        
        self.query_param_sources = [
            r'getQueryParameter\s*\(\s*["\']([^"\']+)["\']',
            r'getQuery\s*\(\s*["\']([^"\']+)["\']'
        ]
        
        self.loadurl_sinks = [
            r'loadUrl\s*\(\s*([^)]+)\)',
            r'loadURI\s*\(\s*([^)]+)\)'
        ]
        
        self.validation_patterns = [
            r'URLValidator|isValidUrl|validateUrl',
            r'whitelist|allowlist|trusted.*domain',
            r'\.(matches|startsWith|contains)\s*\(\s*["\']https?://'
        ]
    
    def analyze(self, source_dir: Path, manifest_data: Optional[Dict] = None) -> Dict:
        """
        Perform complete taint analysis on decompiled source
        
        Args:
            source_dir: Path to decompiled sources directory
            manifest_data: Optional manifest data from ManifestParser
            
        Returns:
            Analysis result with status, confidence, and details
        """
        result = {
            'status': 'safe',
            'confidence': 'low',
            'details': '',
            'schemes': [],
            'vulnerabilities': [],
            'validation_detected': False
        }
        
        if not source_dir.exists():
            result['status'] = 'error'
            result['details'] = 'Source directory not found'
            return result
        
        sources_dir = source_dir / 'sources'
        if not sources_dir.exists():
            result['status'] = 'safe'
            result['details'] = 'No sources directory found'
            return result
        
        if manifest_data:
            result['schemes'] = list(manifest_data.get('schemes', []))
        
        file_analysis = self._analyze_files(sources_dir)
        
        if not file_analysis:
            result['status'] = 'safe'
            result['details'] = 'No Java files found'
            return result
        
        vulnerabilities = self._detect_vulnerabilities(file_analysis)
        
        if vulnerabilities:
            result['status'] = 'vulnerable'
            result['confidence'] = self._calculate_confidence(vulnerabilities)
            result['details'] = f'Found {len(vulnerabilities)} potential vulnerabilities'
            result['vulnerabilities'] = vulnerabilities
        else:
            result['status'] = 'safe'
            result['details'] = 'No loadUrl(Intent.data) patterns detected'
        
        result['validation_detected'] = any(
            file['has_validation'] for file in file_analysis.values()
        )
        
        return result
    
    def _analyze_files(self, sources_dir: Path) -> Dict[str, Dict]:
        """Analyze all Java files and build variable tracking"""
        file_data = {}
        
        for java_file in sources_dir.rglob('*.java'):
            content = self._get_file_content(java_file)
            if content is None:
                continue
            
            analysis = {
                'intent_data_vars': set(),
                'loadurl_calls': [],
                'query_params': [],
                'has_validation': False,
                'variables': defaultdict(list)
            }
            
            lines = content.split('\n')
            
            for i, line in enumerate(lines, 1):
                self._track_intent_sources(line, i, analysis)
                self._track_loadurl_calls(line, i, analysis)
                self._track_query_params(line, i, analysis)
                self._detect_validation(line, analysis)
            
            file_data[str(java_file.relative_to(sources_dir))] = analysis
        
        return file_data
    
    def _get_file_content(self, file_path: Path) -> Optional[str]:
        """Safely read file content"""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                return f.read()
        except Exception:
            return None
    
    def _track_intent_sources(self, line: str, line_num: int, analysis: Dict) -> None:
        """Track variables that receive tainted data from Intent"""
        for pattern in self.intent_sources:
            if re.search(pattern, line):
                analysis['intent_data_vars'].add(line_num)
                self._extract_variable_assignment(line, line_num, analysis)
    
    def _track_loadurl_calls(self, line: str, line_num: int, analysis: Dict) -> None:
        """Track loadUrl/loadURI calls"""
        for pattern in self.loadurl_sinks:
            matches = [m.groups() for m in re.finditer(pattern, line)]
            if matches:
                for arg in matches:
                    analysis['loadurl_calls'].append({
                        'line': line_num,
                        'argument': arg[0] if arg else '',
                        'code': line.strip()
                    })
    
    def _track_query_params(self, line: str, line_num: int, analysis: Dict) -> None:
        """Track getQueryParameter calls"""
        for pattern in self.query_param_sources:
            matches = re.finditer(pattern, line)
            for match in matches:
                param_name = match.group(1)
                analysis['query_params'].append({
                    'line': line_num,
                    'param': param_name,
                    'code': line.strip()
                })
                self._extract_variable_assignment(line, line_num, analysis)
    
    def _detect_validation(self, line: str, analysis: Dict) -> None:
        """Detect URL validation patterns"""
        for pattern in self.validation_patterns:
            if re.search(pattern, line, re.IGNORECASE):
                analysis['has_validation'] = True
                break
    
    def _extract_variable_assignment(self, line: str, line_num: int, analysis: Dict) -> None:
        """Extract variable names from assignment statements"""
        assignment_pattern = r'(\w+)\s*[=]=?\s*.*(?:getIntent|getData|getQueryParameter)'
        matches = re.finditer(assignment_pattern, line)
        for match in matches:
            var_name = match.group(1)
            if var_name not in ['if', 'while', 'for', 'return', 'new']:
                analysis['variables'][var_name].append(line_num)
    
    def _detect_vulnerabilities(self, file_data: Dict[str, Dict]) -> List[Dict]:
        """Detect vulnerabilities based on file analysis"""
        vulnerabilities = []
        
        for file_path, analysis in file_data.items():
            if not analysis['loadurl_calls']:
                continue
            
            if not analysis['intent_data_vars'] or not analysis['query_params']:
                continue
            
            for loadurl in analysis['loadurl_calls']:
                arg = loadurl['argument']
                
                vuln_type = self._check_vulnerability_type(arg, analysis)
                
                if vuln_type:
                    vulnerabilities.append({
                        'file': file_path,
                        'line': loadurl['line'],
                        'type': vuln_type,
                        'code': loadurl['code'],
                        'has_validation': analysis['has_validation']
                    })
        
        return vulnerabilities
    
    def _check_vulnerability_type(self, argument: str, analysis: Dict) -> Optional[str]:
        """
        Check if loadUrl argument is potentially tainted
        
        Returns vulnerability type or None
        """
        if not argument.strip():
            return None
        
        arg_clean = argument.strip(' \t\'"')
        
        if re.match(r'^["\']https?://', arg_clean):
            return None
        
        if 'getData' in argument or 'getQuery' in argument:
            return 'direct_taint'
        
        for var_name in analysis['variables']:
            if var_name in argument:
                if self._is_variable_assignment(argument, var_name):
                    return 'variable_taint'
                if self._is_function_call(argument, var_name):
                    return 'function_taint'
        
        return 'unknown_taint'
    
    def _is_variable_assignment(self, argument: str, var_name: str) -> bool:
        """Check if argument is exactly a variable (not part of expression)"""
        pattern = rf'^\s*{re.escape(var_name)}\s*$'
        return bool(re.match(pattern, argument))
    
    def _is_function_call(self, argument: str, var_name: str) -> bool:
        """Check if variable is passed to a function"""
        pattern = rf'\b{re.escape(var_name)}\s*[,\)]'
        return bool(re.search(pattern, argument))
    
    def _calculate_confidence(self, vulnerabilities: List[Dict]) -> str:
        """Calculate confidence level based on vulnerability types"""
        if not vulnerabilities:
            return 'low'
        
        high_confidence_types = ['direct_taint', 'variable_taint']
        
        if any(v['type'] in high_confidence_types for v in vulnerabilities):
            return 'high'
        
        return 'medium'
    
    def save_result(self, result: Dict, output_path: Path) -> None:
        """Save analysis result to JSON file"""
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
