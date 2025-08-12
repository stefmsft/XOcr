"""
Profile Manager for handling document analysis profiles.
Profiles define what data to extract and how to format output.
"""

import json
import yaml
from pathlib import Path
from typing import Dict, Any
from pydantic import BaseModel, Field
from dataclasses import dataclass


class ProfileManager:
    """
    Manages analysis profiles for document processing.
    """
    
    def __init__(self, profiles_dir: str = "./profiles"):
        self.profiles_dir = Path(profiles_dir)
        self.profiles_dir.mkdir(exist_ok=True)
        
        # Create default profile if it doesn't exist
        default_profile_path = self.profiles_dir / "default.yaml"
        if not default_profile_path.exists():
            self._create_default_profile()
    
    def load_profile(self, profile_name: str) -> Dict[str, Any]:
        """
        Load a processing profile.
        
        Args:
            profile_name: Name of the profile to load
            
        Returns:
            Profile configuration dictionary
        """
        profile_path = self.profiles_dir / f"{profile_name}.yaml"
        
        if not profile_path.exists():
            raise FileNotFoundError(f"Profile '{profile_name}' not found at {profile_path}")
        
        with open(profile_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    
    def _create_default_profile(self):
        """Create a default profile for general document processing."""
        default_config = {
            "name": "default",
            "description": "Default profile for general document analysis",
            "document_type": "general",
            
            "ocr_settings": {
                "with_positions": False,
                "language": "en",
                "min_confidence": 0.7,
                "params": {
                    "use_angle_cls": True,
                    "high_resolution": False
                }
            },
            
            "areas_of_interest": {
                "priority_sections": [
                    "headers",
                    "main_content", 
                    "tables",
                    "lists"
                ],
                "ignore_patterns": [
                    "footer",
                    "page_number",
                    "watermark",
                    "copyright"
                ]
            },
            
            "ai_processing": {
                "extraction_focus": [
                    "key_facts",
                    "important_dates",
                    "names",
                    "amounts",
                    "addresses"
                ],
                "structure_requirements": {
                    "summary_length": "concise",
                    "detail_level": "medium",
                    "include_confidence": True
                }
            },
            
            "output_format": {
                "json_schema": {
                    "summary": "string",
                    "key_entities": "array",
                    "important_dates": "array", 
                    "document_type": "string",
                    "confidence_score": "float"
                },
                "markdown_template": {
                    "include_summary": True,
                    "include_metadata": True,
                    "include_raw_sections": False,
                    "formatting_style": "professional"
                }
            }
        }
        
        profile_path = self.profiles_dir / "default.yaml"
        with open(profile_path, 'w', encoding='utf-8') as f:
            yaml.dump(default_config, f, default_flow_style=False, sort_keys=False)
        
        print(f"Created default profile at: {profile_path}")