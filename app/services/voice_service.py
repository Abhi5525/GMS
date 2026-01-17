# app/services/voice_service.py
import whisper
import tempfile
import base64
import json
import re
from typing import Dict, Any

class VoiceProcessingService:
    def __init__(self):
        # Load whisper model (choose based on available memory)
        # Options: "tiny", "base", "small", "medium", "large"
        self.model = whisper.load_model("base")  # Requires ~1GB RAM
        
    def process_audio_file(self, audio_path: str) -> Dict[str, Any]:
        """Transcribe audio file using Whisper"""
        result = self.model.transcribe(audio_path)
        transcript = result["text"]
        
        # Parse the transcript for automotive service details
        parsed_data = self.parse_service_transcript(transcript)
        
        return {
            "transcript": transcript,
            "parsed_data": parsed_data,
            "confidence": result.get("confidence", 0.8)
        }
    
    def parse_service_transcript(self, text: str) -> Dict[str, Any]:
        """Extract structured information from service transcript"""
        text_lower = text.lower()
        
        # Extract registration number patterns
        registration_patterns = [
            r'[A-Z]{2}\s?\d{2}\s?[A-Z]{1,2}\s?\d{4}',  # MH 12 AB 1234
            r'\b\d{4}\b',  # Simple 4-digit number
            r'[A-Z]{3}-\d{4}',  # ABC-1234
        ]
        
        registration = None
        for pattern in registration_patterns:
            match = re.search(pattern, text.upper())
            if match:
                registration = match.group()
                break
        
        # Common automotive parts dictionary
        parts_dict = {
            'engine oil': 'Engine Oil',
            'oil filter': 'Oil Filter',
            'air filter': 'Air Filter',
            'brake': 'Brake Pads',
            'brake pad': 'Brake Pads',
            'brake disc': 'Brake Disc',
            'tire': 'Tire',
            'tyre': 'Tire',
            'battery': 'Battery',
            'spark plug': 'Spark Plug',
            'clutch': 'Clutch Plate',
            'alternator': 'Alternator',
            'radiator': 'Radiator',
        }
        
        # Extract parts mentioned
        parts_replaced = []
        parts_repaired = []
        
        for keyword, part_name in parts_dict.items():
            if keyword in text_lower:
                if 'replaced' in text_lower or 'changed' in text_lower:
                    parts_replaced.append(part_name)
                elif 'repaired' in text_lower or 'fixed' in text_lower:
                    parts_repaired.append(part_name)
        
        # Extract cost if mentioned
        cost_match = re.search(r'(\d+)\s*(rs|rupees|₹)', text_lower)
        cost = float(cost_match.group(1)) if cost_match else None
        
        return {
            "vehicle_registration": registration,
            "parts_replaced": parts_replaced,
            "parts_repaired": parts_repaired,
            "estimated_cost": cost,
            "service_type": self.detect_service_type(text_lower)
        }
    
    def detect_service_type(self, text: str) -> str:
        if any(word in text for word in ['regular', 'service', 'maintenance']):
            return 'regular'
        elif any(word in text for word in ['repair', 'broken', 'damaged']):
            return 'repair'
        elif any(word in text for word in ['emergency', 'urgent', 'breakdown']):
            return 'emergency'
        return 'regular'