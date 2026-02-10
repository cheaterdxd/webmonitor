"""
Content classification using local LLM (Ollama)
"""

import json
from typing import Dict, Any, List, Optional
from datetime import datetime

try:
    import ollama
except ImportError:
    ollama = None

from rich.console import Console

console = Console()

class ContentClassifier:
    """Classifier for web content using Ollama LLM"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.llm_config = config.get('llm', {})
        self.model_name = self.llm_config.get('model', 'llama3:8b')
        self.endpoint = self.llm_config.get('endpoint', 'http://localhost:11434')
        
    def classify_content(self, content: Dict[str, Any], interests: Dict[str, Any]) -> Dict[str, Any]:
        """Classify content relevance based on user interests"""
        if ollama is None:
            return self._fallback_classification(content, interests)
        
        try:
            return self._classify_with_ollama(content, interests)
        except Exception as e:
            console.print(f"[red]LLM classification failed: {e}[/red]")
            return self._fallback_classification(content, interests)
    
    def _classify_with_ollama(self, content: Dict[str, Any], interests: Dict[str, Any]) -> Dict[str, Any]:
        """Classify content using Ollama LLM"""
        user_interests = interests.get('user_interests', {})
        description = user_interests.get('description', '')
        keywords = user_interests.get('keywords', [])
        
        # Build classification prompt
        prompt = self._build_classification_prompt(content, description, keywords)
        
        # Call Ollama
        response = ollama.chat(
            model=self.model_name,
            messages=[{'role': 'user', 'content': prompt}]
        )
        
        # Parse response
        llm_response = response['message']['content']
        return self._parse_llm_response(llm_response, content)
    
    def _build_classification_prompt(self, content: Dict[str, Any], description: str, keywords: List[str]) -> str:
        """Build prompt for LLM classification"""
        text_content = content.get('content', '')[:2000]  # Limit content length
        
        prompt = f"""
        You are a content classification AI. Your task is to determine if the following web content is relevant to the user's interests.

        User Interests: {description}
        Keywords: {', '.join(keywords)}

        Web Content to Analyze:
        Title: {content.get('title', 'N/A')}
        Content: {text_content}
        URL: {content.get('url', 'N/A')}
        Site: {content.get('site', 'N/A')}

        Please analyze this content and provide:
        1. Relevance score (0.0 to 1.0)
        2. Category classification
        3. Key matching points
        4. Brief summary

        Respond in JSON format like this:
        {{
            "relevance_score": 0.85,
            "category": "Technology",
            "key_points": ["AI advancement", "machine learning"],
            "summary": "Brief summary of why this is relevant",
            "is_relevant": true
        }}
        """
        
        return prompt
    
    def _parse_llm_response(self, llm_response: str, original_content: Dict[str, Any]) -> Dict[str, Any]:
        """Parse LLM response and combine with original content"""
        try:
            # Try to extract JSON from response
            import re
            json_match = re.search(r'\{.*\}', llm_response, re.DOTALL)
            
            if json_match:
                classification = json.loads(json_match.group())
            else:
                # Fallback if no JSON found
                classification = {
                    'relevance_score': 0.5,
                    'category': 'Unknown',
                    'key_points': [],
                    'summary': 'Could not parse LLM response',
                    'is_relevant': False
                }
        except:
            classification = {
                'relevance_score': 0.0,
                'category': 'Error',
                'key_points': [],
                'summary': 'Error parsing LLM response',
                'is_relevant': False
            }
        
        # Combine with original content
        result = original_content.copy()
        result.update({
            'classification': classification,
            'classification_timestamp': datetime.now().isoformat(),
            'llm_used': True
        })
        
        return result
    
    def _fallback_classification(self, content: Dict[str, Any], interests: Dict[str, Any]) -> Dict[str, Any]:
        """Fallback classification without LLM (keyword matching)"""
        user_interests = interests.get('user_interests', {})
        keywords = user_interests.get('keywords', [])
        
        text_content = f"{content.get('title', '')} {content.get('content', '')}".lower()
        
        # Count keyword matches
        matches = 0
        matched_keywords = []
        
        for keyword in keywords:
            keyword_lower = keyword.lower()
            if keyword_lower in text_content:
                matches += 1
                matched_keywords.append(keyword)
        
        # Calculate relevance score
        relevance_score = matches / len(keywords) if keywords else 0.0
        is_relevant = relevance_score >= 0.3  # 30% keyword match threshold
        
        classification = {
            'relevance_score': relevance_score,
            'category': 'Keyword Match',
            'key_points': matched_keywords,
            'summary': f"Found {matches} keyword matches: {', '.join(matched_keywords)}",
            'is_relevant': is_relevant
        }
        
        # Combine with original content
        result = content.copy()
        result.update({
            'classification': classification,
            'classification_timestamp': datetime.now().isoformat(),
            'llm_used': False,
            'method': 'keyword_matching'
        })
        
        return result
    
    def test_connection(self) -> bool:
        """Test if Ollama is available and model exists"""
        if ollama is None:
            console.print("[red]Ollama library not installed[/red]")
            return False
        
        try:
            # Check if Ollama is running
            models = ollama.list()
            model_names = [model['name'] for model in models.get('models', [])]
            
            if self.model_name in model_names:
                console.print(f"[green]✅ Found model: {self.model_name}[/green]")
                return True
            else:
                console.print(f"[yellow]Model {self.model_name} not found. Available models: {model_names}[/yellow]")
                return False
                
        except Exception as e:
            console.print(f"[red]Cannot connect to Ollama: {e}[/red]")
            return False
    
    def extract_keypoints_from_description(self, description: str) -> List[str]:
        """Extract key points from user description using LLM"""
        if ollama is None:
            # Simple keyword extraction fallback
            return description.lower().split()[:10]
        
        try:
            prompt = f"""
            Extract 5-10 key concepts from this description of user interests:
            "{description}"
            
            Return only the key concepts as a JSON array of strings.
            Example: ["AI technology", "machine learning", "data science"]
            """
            
            response = ollama.chat(
                model=self.model_name,
                messages=[{'role': 'user', 'content': prompt}]
            )
            
            # Parse response
            import re
            json_match = re.search(r'\[.*\]', response['message']['content'], re.DOTALL)
            
            if json_match:
                return json.loads(json_match.group())
            else:
                return description.lower().split()[:10]
                
        except:
            return description.lower().split()[:10]