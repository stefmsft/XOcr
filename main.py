#!/usr/bin/env python3
"""
XOcr - OCR + AI Document Analysis Pipeline
Main entry point for the application.
"""

import click
from dotenv import load_dotenv
import os
from pathlib import Path

from ocr_engine import OCREngine
from profile_manager import ProfileManager

# Load environment variables
load_dotenv()

@click.command()
@click.argument('input_file', type=click.Path(exists=True))
@click.option('--profile', '-p', default=None, help='Processing profile to use (defaults to .env DEFAULT_PROFILE)')
@click.option('--output-dir', '-o', default='./output', help='Output directory')
@click.option('--raw-only', is_flag=True, help='Only output raw OCR text (skip AI processing)')
@click.option('--with-positions', is_flag=True, help='Extract text with position information for table analysis (overrides profile setting)')
def main(input_file, profile, output_dir, raw_only, with_positions):
    """
    Process INPUT_FILE through OCR and AI analysis.
    
    Supports PDF, PNG, JPG, and other image formats.
    """
    input_path = Path(input_file)
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)
    
    # Load profile (from CLI param, .env, or default)
    profile_manager = ProfileManager()
    if profile is None:
        profile = os.getenv('DEFAULT_PROFILE', 'default')
    
    try:
        profile_config = profile_manager.load_profile(profile)
        click.echo(f"Using profile: {profile} (document_type: {profile_config.get('document_type', 'unknown')})")
    except FileNotFoundError:
        click.echo(f"Profile '{profile}' not found, using default profile")
        profile_config = profile_manager.load_profile('default')
    
    # Extract OCR settings from profile
    ocr_settings = profile_config.get('ocr_settings', {})
    profile_with_positions = ocr_settings.get('with_positions', False)
    ocr_language = ocr_settings.get('language', 'en')
    
    # CLI parameters override profile settings
    use_positions = with_positions or profile_with_positions or not raw_only
    
    # Initialize OCR engine with profile settings
    ocr_engine = OCREngine(lang=ocr_language)
    
    # Process the file
    click.echo(f"Processing {input_path.name}...")
    click.echo(f"OCR settings: positions={use_positions}, language={ocr_language}")
    
    if use_positions:
        # Extract with position information for table analysis
        raw_text, position_data = ocr_engine.extract_text(input_path, with_positions=True)
        
        # Save raw OCR output
        raw_output_file = output_path / f"{input_path.stem}_raw.txt"
        with open(raw_output_file, 'w', encoding='utf-8') as f:
            f.write(raw_text)
        
        # Save position data
        positions_file = output_path / f"{input_path.stem}_positions.json"
        with open(positions_file, 'w', encoding='utf-8') as f:
            import json
            json.dump(position_data, f, indent=2)
        
        # Analyze table structure for bank statements
        click.echo("Analyzing table structure...")
        table_analysis = ocr_engine.analyze_table_structure(position_data)
        
        # Save table analysis
        analysis_file = output_path / f"{input_path.stem}_table_analysis.json"
        with open(analysis_file, 'w', encoding='utf-8') as f:
            json.dump(table_analysis, f, indent=2)
        
        click.echo(f"Raw OCR output saved to: {raw_output_file}")
        click.echo(f"Position data saved to: {positions_file}")
        click.echo(f"Table analysis saved to: {analysis_file}")
        
        # Show column detection results
        if table_analysis["column_boundaries"]:
            click.echo(f"Detected {len(table_analysis['column_boundaries'])} columns at x-positions: {table_analysis['column_boundaries']}")
        
    else:
        # Simple text extraction only
        raw_text = ocr_engine.extract_text(input_path, with_positions=False)
        
        # Save raw OCR output
        raw_output_file = output_path / f"{input_path.stem}_raw.txt"
        with open(raw_output_file, 'w', encoding='utf-8') as f:
            f.write(raw_text)
        
        click.echo(f"Raw OCR output saved to: {raw_output_file}")
    
    if raw_only:
        return
    
    # Load profile and process with AI (future implementation)
    profile_manager = ProfileManager()
    profile_config = profile_manager.load_profile(profile)
    
    click.echo(f"AI processing with profile '{profile}' will be implemented next...")

if __name__ == '__main__':
    main()