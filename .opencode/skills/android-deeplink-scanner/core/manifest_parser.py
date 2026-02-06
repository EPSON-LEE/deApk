"""
Manifest Parser for Android Deep Link Scanner
Extracts deep link schemes, hosts, activities from AndroidManifest.xml
"""

import re
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, List, Set, Tuple, Optional


class ManifestParser:
    """Parses AndroidManifest.xml to extract deep link configurations"""
    
    def __init__(self):
        self.namespaces = {
            'android': 'http://schemas.android.com/apk/res/android'
        }
    
    def parse(self, manifest_path: Path) -> Dict:
        """
        Parse AndroidManifest.xml and extract deep link information
        
        Args:
            manifest_path: Path to AndroidManifest.xml
            
        Returns:
            Dictionary with:
            - activities: List of activity configurations
            - schemes: Set of all schemes
            - has_browsable: Boolean indicating BROWSABLE category presence
        """
        if not manifest_path.exists():
            return {
                'activities': [],
                'schemes': set(),
                'has_browsable': False
            }
        
        try:
            with open(manifest_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            root = ET.fromstring(content)
            return self._extract_deep_links(root)
        except ET.ParseError:
            return self._fallback_parse(manifest_path)
    
    def _extract_deep_links(self, root: ET.Element) -> Dict:
        """Extract deep link configurations from parsed XML tree"""
        activities = []
        all_schemes = set()
        has_browsable = False
        
        for application in root.findall('application'):
            for activity in application.findall('activity'):
                activity_info = self._parse_activity(activity)
                if activity_info:
                    activities.append(activity_info)
                    all_schemes.update(activity_info.get('schemes', []))
                    if activity_info.get('has_browsable'):
                        has_browsable = True
            
            for activity_alias in application.findall('activity-alias'):
                activity_info = self._parse_activity(activity_alias)
                if activity_info:
                    activities.append(activity_info)
                    all_schemes.update(activity_info.get('schemes', []))
                    if activity_info.get('has_browsable'):
                        has_browsable = True
        
        return {
            'activities': activities,
            'schemes': all_schemes,
            'has_browsable': has_browsable
        }
    
    def _parse_activity(self, activity_elem: ET.Element) -> Optional[Dict]:
        """
        Parse a single activity element for deep link configurations
        
        Returns:
            Activity info dict or None if not relevant
        """
        name = activity_elem.get(f'{{{self.namespaces["android"]}}}name', '')
        exported = activity_elem.get(f'{{{self.namespaces["android"]}}}exported', 'false')
        
        if not name:
            return None
        
        intent_filters = activity_elem.findall('intent-filter')
        deep_link_entries = []
        has_browsable = False
        
        for intent_filter in intent_filters:
            is_browsable, actions, categories, data_entries = self._parse_intent_filter(intent_filter)
            
            if is_browsable:
                has_browsable = True
            
            if is_browsable and data_entries:
                deep_link_entries.extend(data_entries)
        
        if not deep_link_entries:
            return None
        
        return {
            'name': name,
            'exported': exported == 'true',
            'has_browsable': has_browsable,
            'deep_links': deep_link_entries,
            'schemes': list(set(entry['scheme'] for entry in deep_link_entries))
        }
    
    def _parse_intent_filter(self, intent_filter: ET.Element) -> Tuple[bool, List, List, List]:
        """
        Parse intent-filter element
        
        Returns:
            Tuple of (is_browsable, actions, categories, data_entries)
        """
        categories = []
        data_entries = []
        
        for category in intent_filter.findall('category'):
            cat_name = category.get(f'{{{self.namespaces["android"]}}}name', '')
            categories.append(cat_name)
        
        is_browsable = 'android.intent.category.BROWSABLE' in categories
        
        for data in intent_filter.findall('data'):
            data_entry = self._parse_data_element(data)
            if data_entry:
                data_entries.append(data_entry)
        
        return is_browsable, [], categories, data_entries
    
    def _parse_data_element(self, data_elem: ET.Element) -> Optional[Dict]:
        """Parse data element to extract scheme, host, path info"""
        scheme = data_elem.get(f'{{{self.namespaces["android"]}}}scheme', '')
        host = data_elem.get(f'{{{self.namespaces["android"]}}}host', '')
        path = data_elem.get(f'{{{self.namespaces["android"]}}}path', '')
        path_pattern = data_elem.get(f'{{{self.namespaces["android"]}}}pathPattern', '')
        
        if not scheme:
            return None
        
        return {
            'scheme': scheme,
            'host': host,
            'path': path,
            'path_pattern': path_pattern
        }
    
    def _fallback_parse(self, manifest_path: Path) -> Dict:
        """
        Fallback parser using regex when XML parsing fails
        
        This happens with some ODEX/precompiled manifests
        """
        with open(manifest_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        
        schemes = set(re.findall(r'android:scheme="([^"]+)"', content))
        hosts = set(re.findall(r'android:host="([^"]+)"', content))
        activities = set(re.findall(r'android:name="([^"]+)"', content))
        has_browsable = 'BROWSABLE' in content
        
        return {
            'activities': [{
                'name': name,
                'exported': True,
                'has_browsable': has_browsable,
                'deep_links': [{'scheme': scheme} for scheme in schemes],
                'schemes': list(schemes)
            } for name in activities if name],
            'schemes': schemes,
            'has_browsable': has_browsable
        }
