"""
Learning Path Engine for CodeSaathi Platform

This module generates personalized 12-week learning paths based on user profile,
skill level, and goals. Tracks progress and dynamically adjusts paths based on
assessment performance and identified weak areas.

Requirements: 5.1, 5.2, 5.3, 5.4, 5.5, 5.6, 5.7, 5.8
"""

import json
import logging
import uuid
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, asdict
from datetime import datetime

from bedrock_client import BedrockClient, ModelType
from translate_client import TranslateClient
from dynamodb_client import DynamoDBClient
from model_selector import ModelSelector, QueryType

logger = logging.getLogger(__name__)


@dataclass
class Assessment:
    """Assessment for a module"""
    assessment_id: str
    questions: List[str]
    passing_score: float
    user_score: Optional[float] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return asdict(self)


@dataclass
class Project:
    """Project for hands-on practice"""
    project_id: str
    title: str
    description: str
    difficulty: str
    estimated_hours: int
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return asdict(self)



@dataclass
class Resource:
    """Learning resource"""
    resource_id: str
    title: str
    type: str  # video, article, documentation, tutorial
    url: str
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return asdict(self)


@dataclass
class Module:
    """Weekly learning module"""
    module_id: str
    week_number: int
    title: str
    topics: List[str]
    projects: List[Project]
    resources: List[Resource]
    assessment: Assessment
    completed: bool = False
    completion_date: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        result = asdict(self)
        result['projects'] = [p.to_dict() if hasattr(p, 'to_dict') else p for p in self.projects]
        result['resources'] = [r.to_dict() if hasattr(r, 'to_dict') else r for r in self.resources]
        result['assessment'] = self.assessment.to_dict() if hasattr(self.assessment, 'to_dict') else self.assessment
        return result


@dataclass
class LearningPath:
    """Complete learning path"""
    path_id: str
    user_id: str
    target_skill: str
    current_level: str
    duration_weeks: int
    created_at: str
    modules: List[Module]
    overall_progress: float = 0.0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        result = asdict(self)
        result['modules'] = [m.to_dict() if hasattr(m, 'to_dict') else m for m in self.modules]
        return result



class LearningPathEngine:
    """
    Generates personalized 12-week learning paths based on user profile and goals.
    
    This engine uses AWS Bedrock (Claude 3.5 Sonnet) to generate comprehensive
    learning paths tailored to Indian tech industry requirements, considering
    user's skill level, completed topics, and weak areas.
    """
    
    def __init__(
        self,
        bedrock_client: Optional[BedrockClient] = None,
        translate_client: Optional[TranslateClient] = None,
        dynamodb_client: Optional[DynamoDBClient] = None,
        model_selector: Optional[ModelSelector] = None
    ):
        """
        Initialize Learning Path Engine.
        
        Args:
            bedrock_client: AWS Bedrock client for AI generation
            translate_client: Amazon Translate client for multilingual support
            dynamodb_client: DynamoDB client for data persistence
            model_selector: Model selection service
        """
        self.bedrock_client = bedrock_client or BedrockClient()
        self.translate_client = translate_client or TranslateClient()
        self.dynamodb_client = dynamodb_client or DynamoDBClient()
        self.model_selector = model_selector or ModelSelector()
        
        logger.info("Initialized LearningPathEngine")

    def generate_path(
        self,
        user_id: str,
        target_skill: str,
        current_level: str,
        language: str = 'en',
        hours_per_week: int = 10
    ) -> LearningPath:
        """
        Generate a personalized 12-week learning path.
        
        Args:
            user_id: User identifier
            target_skill: Target skill to learn (e.g., "Python", "React", "Data Structures")
            current_level: Current skill level (beginner, intermediate, advanced)
            language: Target language for content
            hours_per_week: Available study hours per week
            
        Returns:
            LearningPath object with 12 weekly modules
        """
        logger.info(f"Generating learning path for {user_id}: {target_skill} ({current_level})")
        
        # Get user context for personalization
        user_context = self.dynamodb_client.get_user_context(user_id)
        completed_topics = user_context.get('completed_topics', []) if user_context else []
        weak_areas = user_context.get('weak_areas', []) if user_context else []
        
        # Select appropriate model
        # Learning path generation is complex, estimate input length
        prompt_length = len(target_skill) + len(str(completed_topics)) + len(str(weak_areas)) + 500
        model_type = self.model_selector.select_model(
            query_type=QueryType.LEARNING_PATH,
            input_length=prompt_length,
            expected_output_length="long"
        )
        
        # Generate path using AI
        prompt = self._create_learning_path_prompt(
            target_skill=target_skill,
            current_level=current_level,
            completed_topics=completed_topics,
            weak_areas=weak_areas,
            hours_per_week=hours_per_week
        )
        
        try:
            # Convert ModelConfig to ModelType for BedrockClient
            from bedrock_client import ModelType
            if 'haiku' in model_type.model_id.lower():
                bedrock_model_type = ModelType.HAIKU
            else:
                bedrock_model_type = ModelType.SONNET
            
            response = self.bedrock_client.converse(
                prompt=prompt,
                model_type=bedrock_model_type,
                max_tokens=4000,
                temperature=0.7
            )
            
            # Extract text from response
            response_text = response.get('content', '')
            
            # Parse AI response
            path_data = self._parse_learning_path_response(response_text)
            
            # Create modules
            modules = []
            for week_num in range(1, 13):
                week_data = path_data.get(f'week_{week_num}', {})
                
                # Create projects
                projects = [
                    Project(
                        project_id=str(uuid.uuid4()),
                        title=p.get('title', ''),
                        description=p.get('description', ''),
                        difficulty=p.get('difficulty', 'medium'),
                        estimated_hours=p.get('estimated_hours', 5)
                    )
                    for p in week_data.get('projects', [])
                ]
                
                # Create resources
                resources = [
                    Resource(
                        resource_id=str(uuid.uuid4()),
                        title=r.get('title', ''),
                        type=r.get('type', 'article'),
                        url=r.get('url', '')
                    )
                    for r in week_data.get('resources', [])
                ]
                
                # Create assessment
                assessment = Assessment(
                    assessment_id=str(uuid.uuid4()),
                    questions=week_data.get('assessment_questions', []),
                    passing_score=70.0
                )
                
                # Create module
                module = Module(
                    module_id=str(uuid.uuid4()),
                    week_number=week_num,
                    title=week_data.get('title', f'Week {week_num}'),
                    topics=week_data.get('topics', []),
                    projects=projects,
                    resources=resources,
                    assessment=assessment
                )
                
                modules.append(module)
            
            # Create learning path
            path_id = str(uuid.uuid4())
            learning_path = LearningPath(
                path_id=path_id,
                user_id=user_id,
                target_skill=target_skill,
                current_level=current_level,
                duration_weeks=12,
                created_at=datetime.utcnow().isoformat(),
                modules=modules
            )
            
            # Translate if needed
            if language != 'en':
                learning_path = self._translate_learning_path(learning_path, language)
            
            # Save to DynamoDB
            self._save_learning_path(learning_path)
            
            logger.info(f"Generated learning path {path_id} for user {user_id}")
            return learning_path
            
        except Exception as e:
            logger.error(f"Error generating learning path: {str(e)}", exc_info=True)
            raise ValueError(f"Failed to generate learning path: {str(e)}")
    
    def _create_learning_path_prompt(
        self,
        target_skill: str,
        current_level: str,
        completed_topics: List[str],
        weak_areas: List[str],
        hours_per_week: int
    ) -> str:
        """Create prompt for AI to generate learning path"""
        
        prompt = f"""You are a curriculum designer creating a 12-week learning path for {target_skill}.

Student Profile:
- Current Level: {current_level}
- Study Time: {hours_per_week} hours/week
- Completed: {', '.join(completed_topics) if completed_topics else 'None'}
- Needs Focus: {', '.join(weak_areas) if weak_areas else 'None'}

Create a JSON object with 12 weeks of content. Each week must have:
1. Specific title (not generic)
2. 3-5 concrete topics
3. 1-2 hands-on projects with detailed descriptions
4. Real learning resources with working URLs
5. 5 assessment questions

CRITICAL: Return ONLY valid JSON. No explanations, no markdown, no code blocks.

Example structure (you must follow this EXACTLY):
{{
  "week_1": {{
    "title": "Python Basics and Setup",
    "topics": ["Installing Python", "Variables and data types", "Basic operators"],
    "projects": [{{
      "title": "Calculator App",
      "description": "Build a command-line calculator",
      "difficulty": "easy",
      "estimated_hours": 4
    }}],
    "resources": [{{
      "title": "Python Official Tutorial",
      "type": "documentation",
      "url": "https://docs.python.org/3/tutorial/"
    }}],
    "assessment_questions": [
      "What is a variable?",
      "How do you print in Python?",
      "What are the basic data types?",
      "How do you take user input?",
      "What is the difference between = and ==?"
    ]
  }},
  "week_2": {{ ... }}
}}

Requirements:
- Use double quotes for all strings
- Add commas after every property except the last one in each object
- No trailing commas
- Progressive difficulty from {current_level}
- Industry-relevant projects
- Real URLs (Python docs, YouTube, GitHub, tutorials)

Generate the complete 12-week JSON now. Remember: ONLY JSON, nothing else."""

        return prompt
    
    def _parse_learning_path_response(self, response: str) -> Dict[str, Any]:
        """Parse AI response into structured data"""
        try:
            logger.info(f"Parsing AI response (length: {len(response)} chars)")
            
            # Try to extract JSON from markdown code blocks first
            import re
            
            # Pattern 1: JSON in markdown code blocks ```json ... ```
            json_code_block = re.search(r'```(?:json)?\s*(\{[\s\S]*?\})\s*```', response)
            if json_code_block:
                json_str = json_code_block.group(1)
                logger.info("Found JSON in markdown code block")
                try:
                    parsed = json.loads(json_str)
                    logger.info(f"Successfully parsed JSON with {len(parsed)} weeks")
                    return parsed
                except json.JSONDecodeError as e:
                    logger.warning(f"JSON in code block has error: {str(e)}, trying to fix...")
                    json_str = self._fix_json_syntax(json_str)
                    parsed = json.loads(json_str)
                    logger.info(f"Successfully parsed fixed JSON with {len(parsed)} weeks")
                    return parsed
            
            # Pattern 2: Plain JSON object
            json_match = re.search(r'\{[\s\S]*\}', response)
            if json_match:
                json_str = json_match.group(0)
                logger.info("Found plain JSON object")
                try:
                    parsed = json.loads(json_str)
                    logger.info(f"Successfully parsed JSON with {len(parsed)} weeks")
                    return parsed
                except json.JSONDecodeError as e:
                    logger.warning(f"JSON has error at position {e.pos}: {str(e)}")
                    logger.debug(f"Error context: {json_str[max(0, e.pos-50):min(len(json_str), e.pos+50)]}")
                    # Try to fix common JSON errors
                    json_str = self._fix_json_syntax(json_str)
                    try:
                        parsed = json.loads(json_str)
                        logger.info(f"Successfully parsed fixed JSON with {len(parsed)} weeks")
                        return parsed
                    except json.JSONDecodeError as e2:
                        logger.error(f"Still failed after fix: {str(e2)}")
                        logger.debug(f"Failed JSON preview: {json_str[:1000]}")
            
            # No JSON found
            logger.warning("Could not find JSON in AI response, using fallback structure")
            logger.debug(f"Response preview: {response[:500]}")
            return self._create_fallback_path()
            
        except Exception as e:
            logger.error(f"Unexpected error parsing response: {str(e)}", exc_info=True)
            return self._create_fallback_path()
    
    def _fix_json_syntax(self, json_str: str) -> str:
        """Attempt to fix common JSON syntax errors"""
        import re
        
        # Fix 1: Remove trailing commas before closing braces/brackets
        json_str = re.sub(r',(\s*[}\]])', r'\1', json_str)
        
        # Fix 2: Add missing commas between objects (common AI error)
        # This is tricky and might not always work, but we can try
        json_str = re.sub(r'}\s*"', r'},"', json_str)
        json_str = re.sub(r']\s*"', r'],"', json_str)
        
        # Fix 3: Remove any text before the first {
        first_brace = json_str.find('{')
        if first_brace > 0:
            json_str = json_str[first_brace:]
        
        # Fix 4: Remove any text after the last }
        last_brace = json_str.rfind('}')
        if last_brace > 0 and last_brace < len(json_str) - 1:
            json_str = json_str[:last_brace+1]
        
        return json_str
    
    def _create_fallback_path(self) -> Dict[str, Any]:
        """Create a basic fallback learning path structure"""
        fallback = {}
        for week in range(1, 13):
            fallback[f'week_{week}'] = {
                'title': f'Week {week}: Core Concepts',
                'topics': [
                    f'Topic {week}.1',
                    f'Topic {week}.2',
                    f'Topic {week}.3'
                ],
                'projects': [
                    {
                        'title': f'Week {week} Project',
                        'description': 'Hands-on project to practice concepts',
                        'difficulty': 'medium',
                        'estimated_hours': 5
                    }
                ],
                'resources': [
                    {
                        'title': 'Official Documentation',
                        'type': 'documentation',
                        'url': 'https://docs.example.com'
                    }
                ],
                'assessment_questions': [
                    f'Question {week}.1?',
                    f'Question {week}.2?',
                    f'Question {week}.3?',
                    f'Question {week}.4?',
                    f'Question {week}.5?'
                ]
            }
        return fallback
    
    def _translate_learning_path(self, learning_path: LearningPath, target_language: str) -> LearningPath:
        """Translate learning path content to target language"""
        # Skip translation for now to avoid API Gateway timeout
        # Translation can be added back as an async process later
        logger.info(f"Skipping translation (language: {target_language}) to avoid timeout")
        return learning_path
    
    def _save_learning_path(self, learning_path: LearningPath) -> None:
        """Save learning path to DynamoDB"""
        try:
            self.dynamodb_client.save_learning_path(learning_path.to_dict())
            logger.info(f"Saved learning path {learning_path.path_id}")
        except Exception as e:
            logger.error(f"Error saving learning path: {str(e)}")
            raise
    
    def update_progress(
        self,
        user_id: str,
        module_id: str,
        completed: bool,
        assessment_score: float
    ) -> Dict[str, Any]:
        """
        Update user progress for a module.
        
        Args:
            user_id: User identifier
            module_id: Module identifier
            completed: Whether module is completed
            assessment_score: Assessment score (0-100)
            
        Returns:
            Updated progress data
        """
        logger.info(f"Updating progress for user {user_id}, module {module_id}")
        
        try:
            # Get current user context
            user_context = self.dynamodb_client.get_user_context(user_id) or {}
            
            # Update completed topics
            completed_topics = user_context.get('completed_topics', [])
            if completed and module_id not in completed_topics:
                completed_topics.append(module_id)
            
            # Update weak areas based on assessment score
            weak_areas = user_context.get('weak_areas', [])
            if assessment_score < 70:
                # Add to weak areas if score is below passing
                if module_id not in weak_areas:
                    weak_areas.append(module_id)
            else:
                # Remove from weak areas if score improved
                if module_id in weak_areas:
                    weak_areas.remove(module_id)
            
            # Calculate overall progress
            total_modules = 12  # 12-week program
            progress_percentage = (len(completed_topics) / total_modules) * 100
            
            # Update user context
            updated_context = {
                'user_id': user_id,
                'context_type': 'learning_progress',
                'completed_topics': completed_topics,
                'weak_areas': weak_areas,
                'progress_percentage': progress_percentage,
                'last_updated': datetime.utcnow().isoformat(),
                'last_module_id': module_id,
                'last_assessment_score': assessment_score
            }
            
            self.dynamodb_client.save_user_context(updated_context)
            
            # Also update the specific learning path
            self._update_learning_path_progress(user_id, module_id, completed, assessment_score)
            
            return {
                'user_id': user_id,
                'module_id': module_id,
                'completed': completed,
                'assessment_score': assessment_score,
                'progress_percentage': progress_percentage,
                'total_completed': len(completed_topics),
                'weak_areas_count': len(weak_areas),
                'updated_at': updated_context['last_updated']
            }
            
        except Exception as e:
            logger.error(f"Error updating progress: {str(e)}", exc_info=True)
            raise ValueError(f"Failed to update progress: {str(e)}")
    
    def _update_learning_path_progress(
        self,
        user_id: str,
        module_id: str,
        completed: bool,
        assessment_score: float
    ) -> None:
        """Update progress in the learning path document"""
        try:
            # Get user's learning paths
            paths = self.dynamodb_client.get_user_learning_paths(user_id)
            
            for path_data in paths:
                # Find the module in this path
                modules = path_data.get('modules', [])
                for module in modules:
                    if module.get('module_id') == module_id:
                        # Update module
                        module['completed'] = completed
                        module['completion_date'] = datetime.utcnow().isoformat() if completed else None
                        module['assessment']['user_score'] = assessment_score
                        
                        # Calculate overall path progress
                        completed_count = sum(1 for m in modules if m.get('completed', False))
                        path_data['overall_progress'] = (completed_count / len(modules)) * 100
                        
                        # Save updated path
                        self.dynamodb_client.save_learning_path(path_data)
                        logger.info(f"Updated learning path progress for module {module_id}")
                        return
            
            logger.warning(f"Module {module_id} not found in any learning path for user {user_id}")
            
        except Exception as e:
            logger.error(f"Error updating learning path progress: {str(e)}")
            # Don't raise - this is a secondary update
    
    def get_user_progress_summary(self, user_id: str) -> Dict[str, Any]:
        """
        Get comprehensive progress summary for a user.
        
        Args:
            user_id: User identifier
            
        Returns:
            Progress summary with statistics
        """
        try:
            # Get user context
            user_context = self.dynamodb_client.get_user_context(user_id) or {}
            
            # Get learning paths
            paths = self.dynamodb_client.get_user_learning_paths(user_id)
            
            # Calculate statistics
            total_paths = len(paths)
            completed_paths = sum(1 for p in paths if p.get('overall_progress', 0) >= 100)
            in_progress_paths = sum(1 for p in paths if 0 < p.get('overall_progress', 0) < 100)
            
            total_modules = sum(len(p.get('modules', [])) for p in paths)
            completed_modules = sum(
                sum(1 for m in p.get('modules', []) if m.get('completed', False))
                for p in paths
            )
            
            return {
                'user_id': user_id,
                'total_learning_paths': total_paths,
                'completed_paths': completed_paths,
                'in_progress_paths': in_progress_paths,
                'total_modules': total_modules,
                'completed_modules': completed_modules,
                'completion_rate': (completed_modules / total_modules * 100) if total_modules > 0 else 0,
                'weak_areas': user_context.get('weak_areas', []),
                'last_updated': user_context.get('last_updated'),
                'learning_paths': [
                    {
                        'path_id': p.get('path_id'),
                        'target_skill': p.get('target_skill'),
                        'progress': p.get('overall_progress', 0),
                        'created_at': p.get('created_at')
                    }
                    for p in paths
                ]
            }
            
        except Exception as e:
            logger.error(f"Error getting progress summary: {str(e)}", exc_info=True)
            raise ValueError(f"Failed to get progress summary: {str(e)}")
