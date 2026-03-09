"""
Interview Preparation Bot Service

This service conducts multi-turn technical interviews in the user's native language.
It starts with easy warm-up questions, gradually increases difficulty, provides hints
when users struggle, and generates detailed feedback at the end.

Requirements: 7.1, 7.2, 7.3, 7.4, 7.5, 7.6, 7.7, 7.8
"""

import json
import logging
import time
import hashlib
from typing import Dict, Any, List, Optional
from datetime import datetime
from dataclasses import dataclass, asdict

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)


@dataclass
class InterviewQuestion:
    """Represents a single interview question"""
    question_number: int
    question_text: str
    difficulty: str  # easy, medium, hard
    topic: str
    expected_concepts: List[str]


@dataclass
class InterviewResponse:
    """Response from the interview bot"""
    interview_id: str
    question: Optional[InterviewQuestion]
    feedback: Optional[str]
    hint: Optional[str]
    is_complete: bool
    performance_summary: Optional[Dict[str, Any]]
    
    def to_dict(self) -> Dict[str, Any]:
        result = {
            'interview_id': self.interview_id,
            'is_complete': self.is_complete
        }
        
        if self.question:
            result['question'] = {
                'question_number': self.question.question_number,
                'question_text': self.question.question_text,
                'difficulty': self.question.difficulty,
                'topic': self.question.topic
            }
        
        if self.feedback:
            result['feedback'] = self.feedback
        
        if self.hint:
            result['hint'] = self.hint
        
        if self.performance_summary:
            result['performance_summary'] = self.performance_summary
        
        return result


class InterviewBotService:
    """
    Service for conducting technical interview simulations
    
    Features:
    - Multi-turn technical interviews
    - Progressive difficulty (easy → medium → hard)
    - Contextual hints without giving away solutions
    - Detailed performance feedback
    - Multilingual support
    - Realistic interview scenarios from top Indian tech companies
    """
    
    def __init__(
        self,
        bedrock_client,
        translate_client,
        dynamodb_client,
        cache_service,
        model_selector
    ):
        """
        Initialize the Interview Bot Service
        
        Args:
            bedrock_client: Client for AWS Bedrock API
            translate_client: Client for Amazon Translate
            dynamodb_client: Client for DynamoDB operations
            cache_service: Service for caching responses
            model_selector: Service for selecting appropriate AI model
        """
        self.bedrock_client = bedrock_client
        self.translate_client = translate_client
        self.dynamodb_client = dynamodb_client
        self.cache_service = cache_service
        self.model_selector = model_selector
        
        # Interview configuration
        self.max_questions = 5
        self.difficulty_progression = ['easy', 'easy', 'medium', 'medium', 'hard']
    
    def start_interview(
        self,
        user_id: str,
        topic: str,
        language: str,
        skill_level: str = 'intermediate'
    ) -> InterviewResponse:
        """
        Start a new interview simulation
        
        Args:
            user_id: User identifier
            topic: Interview topic (e.g., "Data Structures", "Python", "System Design")
            language: Target language for interview (hi, ta, te, bn, mr, gu, en)
            skill_level: User's skill level (beginner, intermediate, advanced)
        
        Returns:
            InterviewResponse with first question
        """
        try:
            # Validate inputs
            self._validate_inputs(user_id, topic, language)
            
            # Generate interview ID
            interview_id = self._generate_interview_id(user_id, topic)
            
            # Get user context for personalization
            user_context = self._get_user_context(user_id)
            
            # Initialize interview state
            interview_state = {
                'interview_id': interview_id,
                'user_id': user_id,
                'topic': topic,
                'language': language,
                'skill_level': skill_level,
                'current_question_number': 1,
                'questions_asked': [],
                'user_responses': [],
                'hints_given': [],
                'started_at': datetime.utcnow().isoformat(),
                'status': 'in_progress'
            }
            
            # Store interview state
            self._save_interview_state(interview_state)
            
            # Generate first question (easy warm-up)
            first_question = self._generate_question(
                interview_id=interview_id,
                question_number=1,
                difficulty='easy',
                topic=topic,
                language=language,
                user_context=user_context,
                previous_responses=[]
            )
            
            # Update interview state with first question
            interview_state['questions_asked'].append(asdict(first_question))
            self._save_interview_state(interview_state)
            
            logger.info(f"Started interview {interview_id} for user {user_id} on topic {topic}")
            
            return InterviewResponse(
                interview_id=interview_id,
                question=first_question,
                feedback=None,
                hint=None,
                is_complete=False,
                performance_summary=None
            )
            
        except Exception as e:
            logger.error(f"Error starting interview: {str(e)}")
            raise
    
    def submit_answer(
        self,
        interview_id: str,
        user_id: str,
        answer: str,
        request_hint: bool = False
    ) -> InterviewResponse:
        """
        Submit an answer to the current interview question
        
        Args:
            interview_id: Interview session identifier
            user_id: User identifier
            answer: User's answer to the current question
            request_hint: Whether user is requesting a hint
        
        Returns:
            InterviewResponse with feedback and next question or completion summary
        """
        try:
            # Get interview state
            interview_state = self._get_interview_state(interview_id, user_id)
            
            if interview_state['status'] == 'completed':
                raise ValueError("Interview already completed")
            
            # Convert Decimal to int (DynamoDB returns Decimal)
            current_question_number = int(interview_state['current_question_number'])
            language = interview_state['language']
            topic = interview_state['topic']
            
            # If requesting hint, provide hint without moving forward
            if request_hint:
                hint = self._generate_hint(
                    interview_state=interview_state,
                    question_number=current_question_number,
                    language=language
                )
                
                # Track hint given
                interview_state['hints_given'].append({
                    'question_number': current_question_number,
                    'hint': hint,
                    'timestamp': datetime.utcnow().isoformat()
                })
                self._save_interview_state(interview_state)
                
                return InterviewResponse(
                    interview_id=interview_id,
                    question=None,
                    feedback=None,
                    hint=hint,
                    is_complete=False,
                    performance_summary=None
                )
            
            # Evaluate the answer
            evaluation = self._evaluate_answer(
                interview_state=interview_state,
                question_number=current_question_number,
                answer=answer,
                language=language
            )
            
            # Store user response with evaluation
            interview_state['user_responses'].append({
                'question_number': current_question_number,
                'answer': answer,
                'evaluation': evaluation,
                'timestamp': datetime.utcnow().isoformat()
            })
            
            # Check if interview should continue
            if current_question_number >= self.max_questions:
                # Interview complete - generate feedback
                interview_state['status'] = 'completed'
                interview_state['completed_at'] = datetime.utcnow().isoformat()
                self._save_interview_state(interview_state)
                
                performance_summary = self._generate_performance_feedback(
                    interview_state=interview_state,
                    language=language
                )
                
                # Update user context with interview results
                self._update_user_context_with_interview(user_id, interview_state, performance_summary)
                
                logger.info(f"Completed interview {interview_id} for user {user_id}")
                
                return InterviewResponse(
                    interview_id=interview_id,
                    question=None,
                    feedback=evaluation['feedback'],
                    hint=None,
                    is_complete=True,
                    performance_summary=performance_summary
                )
            
            # Generate next question with increased difficulty
            next_question_number = current_question_number + 1
            next_difficulty = self.difficulty_progression[next_question_number - 1]
            
            user_context = self._get_user_context(interview_state['user_id'])
            
            next_question = self._generate_question(
                interview_id=interview_id,
                question_number=next_question_number,
                difficulty=next_difficulty,
                topic=topic,
                language=language,
                user_context=user_context,
                previous_responses=interview_state['user_responses']
            )
            
            # Update interview state
            interview_state['current_question_number'] = next_question_number
            interview_state['questions_asked'].append(asdict(next_question))
            self._save_interview_state(interview_state)
            
            return InterviewResponse(
                interview_id=interview_id,
                question=next_question,
                feedback=evaluation['feedback'],
                hint=None,
                is_complete=False,
                performance_summary=None
            )
            
        except Exception as e:
            logger.error(f"Error submitting answer: {str(e)}")
            raise
    
    def _validate_inputs(self, user_id: str, topic: str, language: str) -> None:
        """Validate input parameters"""
        if not user_id or not isinstance(user_id, str):
            raise ValueError("user_id must be a non-empty string")
        
        if not topic or not isinstance(topic, str):
            raise ValueError("topic must be a non-empty string")
        
        supported_languages = ['hi', 'ta', 'te', 'bn', 'mr', 'gu', 'en']
        if language not in supported_languages:
            raise ValueError(f"language must be one of {supported_languages}")
    
    def _generate_interview_id(self, user_id: str, topic: str) -> str:
        """Generate unique interview ID"""
        timestamp = str(time.time())
        content = f"{user_id}:{topic}:{timestamp}"
        return f"interview_{hashlib.md5(content.encode()).hexdigest()[:16]}"
    
    def _get_user_context(self, user_id: str) -> Dict[str, Any]:
        """Retrieve user context from DynamoDB"""
        try:
            context = self.dynamodb_client.get_user_context(
                user_id=user_id,
                context_type='profile'
            )
            return context if context else self._create_default_context(user_id)
        except Exception as e:
            logger.warning(f"Could not retrieve user context: {e}")
            return self._create_default_context(user_id)
    
    def _create_default_context(self, user_id: str) -> Dict[str, Any]:
        """Create default user context"""
        return {
            'user_id': user_id,
            'skill_level': 'intermediate',
            'completed_topics': [],
            'weak_areas': [],
            'frequent_errors': [],
            'interview_history': []
        }
    
    def _save_interview_state(self, interview_state: Dict[str, Any]) -> None:
        """Save interview state to DynamoDB"""
        try:
            # Use save_user_context with 'interview' context type
            self.dynamodb_client.save_user_context(
                user_id=interview_state['user_id'],
                context_type=f"interview_{interview_state['interview_id']}",
                context_data=interview_state
            )
        except Exception as e:
            logger.error(f"Error saving interview state: {e}")
            raise
    
    def _get_interview_state(self, interview_id: str, user_id: str) -> Dict[str, Any]:
        """Retrieve interview state from DynamoDB"""
        try:
            # Use get_user_context with interview-specific context type
            state = self.dynamodb_client.get_user_context(
                user_id=user_id,
                context_type=f"interview_{interview_id}"
            )
            
            if not state:
                raise ValueError(f"Interview {interview_id} not found")
            
            if state.get('user_id') != user_id:
                raise ValueError("Interview does not belong to this user")
            
            return state
        except Exception as e:
            logger.error(f"Error retrieving interview state: {e}")
            raise
    
    def _generate_question(
        self,
        interview_id: str,
        question_number: int,
        difficulty: str,
        topic: str,
        language: str,
        user_context: Dict[str, Any],
        previous_responses: List[Dict[str, Any]]
    ) -> InterviewQuestion:
        """
        Generate an interview question using Bedrock
        
        Uses Claude 3.5 Sonnet for better reasoning about interview scenarios
        """
        # Build prompt for question generation
        prompt = self._build_question_prompt(
            question_number=question_number,
            difficulty=difficulty,
            topic=topic,
            user_context=user_context,
            previous_responses=previous_responses
        )
        
        # Select model (use Sonnet for interview quality)
        model_config = self.model_selector.select_model(
            query_type='interview',
            input_length=len(prompt),
            expected_output_length='medium'
        )
        
        # Generate question using Bedrock
        try:
            # Import ModelType
            from bedrock_client import ModelType
            
            # Determine model type from model_id attribute
            if 'haiku' in model_config.model_id.lower():
                model_type = ModelType.HAIKU
            else:
                model_type = ModelType.SONNET
            
            response = self.bedrock_client.converse(
                prompt=prompt,
                model_type=model_type,
                max_tokens=model_config.max_tokens,
                temperature=model_config.temperature
            )
            
            question_text = response['content']
            
            # Translate if needed
            if language != 'en':
                question_text = self.translate_client.translate_text(
                    text=question_text,
                    source_language='en',
                    target_language=language
                )
            
            # Parse question details
            question = InterviewQuestion(
                question_number=question_number,
                question_text=question_text,
                difficulty=difficulty,
                topic=topic,
                expected_concepts=self._extract_concepts_from_question(question_text)
            )
            
            return question
            
        except Exception as e:
            logger.error(f"Error generating question: {e}")
            raise
    
    def _build_question_prompt(
        self,
        question_number: int,
        difficulty: str,
        topic: str,
        user_context: Dict[str, Any],
        previous_responses: List[Dict[str, Any]]
    ) -> str:
        """Build prompt for question generation"""
        prompt = f"""You are conducting a technical interview for a software engineering position at a top Indian tech company.

Interview Context:
- Question Number: {question_number} of {self.max_questions}
- Difficulty Level: {difficulty}
- Topic: {topic}
- Candidate Skill Level: {user_context.get('skill_level', 'intermediate')}

"""
        
        if previous_responses:
            prompt += "Previous Questions and Responses:\n"
            for resp in previous_responses[-2:]:  # Last 2 for context
                prompt += f"Q{resp['question_number']}: {resp.get('question_text', 'N/A')}\n"
                prompt += f"Answer Quality: {resp['evaluation'].get('quality', 'N/A')}\n\n"
        
        prompt += f"""Generate a {difficulty} level technical interview question on {topic}.

Requirements:
1. The question should be realistic and commonly asked at top tech companies
2. For difficulty level '{difficulty}':
   - easy: Basic concepts, simple problem-solving
   - medium: Moderate complexity, requires good understanding
   - hard: Complex scenarios, advanced concepts, optimization
3. Build upon previous questions if applicable
4. Make it practical and relevant to real-world scenarios
5. The question should allow for follow-up discussion

Provide ONLY the question text, no additional commentary."""
        
        return prompt
    
    def _extract_concepts_from_question(self, question_text: str) -> List[str]:
        """Extract key concepts from question text"""
        # Simple keyword extraction (can be enhanced with NLP)
        concepts = []
        keywords = [
            'array', 'string', 'tree', 'graph', 'hash', 'stack', 'queue',
            'recursion', 'dynamic programming', 'sorting', 'searching',
            'complexity', 'optimization', 'algorithm', 'data structure'
        ]
        
        question_lower = question_text.lower()
        for keyword in keywords:
            if keyword in question_lower:
                concepts.append(keyword)
        
        return concepts if concepts else ['general']
    
    def _generate_hint(
        self,
        interview_state: Dict[str, Any],
        question_number: int,
        language: str
    ) -> str:
        """
        Generate a hint for the current question without giving away the solution
        
        Requirement 7.3: Provide hints without giving away complete solution
        """
        # Convert Decimal to int if needed (DynamoDB returns Decimal)
        question_number = int(question_number)
        current_question = interview_state['questions_asked'][question_number - 1]
        hints_already_given = [
            h for h in interview_state['hints_given']
            if int(h['question_number']) == question_number
        ]
        
        hint_level = len(hints_already_given) + 1
        
        prompt = f"""You are helping a candidate during a technical interview.

Question: {current_question['question_text']}
Difficulty: {current_question['difficulty']}
Hint Level: {hint_level} (1=subtle, 2=more direct, 3=very direct but not solution)

Provide a helpful hint that guides the candidate toward the solution without giving it away completely.
The hint should:
1. Point them in the right direction
2. Suggest an approach or concept to consider
3. NOT provide the complete solution or code
4. Be encouraging and supportive

Provide ONLY the hint text."""
        
        try:
            from bedrock_client import ModelType
            
            model_config = self.model_selector.select_model(
                query_type='interview',
                input_length=len(prompt),
                expected_output_length='short'
            )
            
            # Determine model type from model_id attribute
            if 'haiku' in model_config.model_id.lower():
                model_type = ModelType.HAIKU
            else:
                model_type = ModelType.SONNET
            
            response = self.bedrock_client.converse(
                prompt=prompt,
                model_type=model_type,
                max_tokens=500,
                temperature=0.7
            )
            
            hint = response['content']
            
            # Translate if needed
            if language != 'en':
                hint = self.translate_client.translate_text(
                    text=hint,
                    source_language='en',
                    target_language=language
                )
            
            return hint
            
        except Exception as e:
            logger.error(f"Error generating hint: {e}")
            return "Think about the problem step by step. What data structure or algorithm might help here?"
    
    def _evaluate_answer(
        self,
        interview_state: Dict[str, Any],
        question_number: int,
        answer: str,
        language: str
    ) -> Dict[str, Any]:
        """
        Evaluate user's answer to an interview question
        
        Requirement 7.7: Adapt based on user's previous answers
        """
        # Convert Decimal to int if needed (DynamoDB returns Decimal)
        question_number = int(question_number)
        current_question = interview_state['questions_asked'][question_number - 1]
        
        prompt = f"""You are evaluating a candidate's answer during a technical interview.

Question: {current_question['question_text']}
Difficulty: {current_question['difficulty']}
Topic: {current_question['topic']}

Candidate's Answer:
{answer}

Evaluate the answer and provide:
1. Quality assessment (excellent/good/fair/poor)
2. What was done well
3. What could be improved
4. Whether the answer demonstrates understanding of key concepts

Provide your evaluation in JSON format:
{{
    "quality": "excellent|good|fair|poor",
    "strengths": ["point 1", "point 2"],
    "improvements": ["point 1", "point 2"],
    "demonstrates_understanding": true|false,
    "feedback": "Brief encouraging feedback for the candidate"
}}"""
        
        try:
            from bedrock_client import ModelType
            
            model_config = self.model_selector.select_model(
                query_type='interview',
                input_length=len(prompt),
                expected_output_length='medium'
            )
            
            # Determine model type from model_id attribute
            if 'haiku' in model_config.model_id.lower():
                model_type = ModelType.HAIKU
            else:
                model_type = ModelType.SONNET
            
            response = self.bedrock_client.converse(
                prompt=prompt,
                model_type=model_type,
                max_tokens=1000,
                temperature=0.5
            )
            
            evaluation_text = response['content']
            
            # Parse JSON response
            try:
                # Extract JSON from response
                json_start = evaluation_text.find('{')
                json_end = evaluation_text.rfind('}') + 1
                if json_start >= 0 and json_end > json_start:
                    evaluation = json.loads(evaluation_text[json_start:json_end])
                else:
                    raise ValueError("No JSON found in response")
            except:
                # Fallback evaluation
                evaluation = {
                    'quality': 'fair',
                    'strengths': ['Attempted the question'],
                    'improvements': ['Could provide more detail'],
                    'demonstrates_understanding': True,
                    'feedback': 'Good effort! Let\'s move to the next question.'
                }
            
            # Translate feedback if needed
            if language != 'en' and 'feedback' in evaluation:
                evaluation['feedback'] = self.translate_client.translate_text(
                    text=evaluation['feedback'],
                    source_language='en',
                    target_language=language
                )
            
            return evaluation
            
        except Exception as e:
            logger.error(f"Error evaluating answer: {e}")
            return {
                'quality': 'fair',
                'strengths': ['Attempted the question'],
                'improvements': [],
                'demonstrates_understanding': True,
                'feedback': 'Thank you for your answer. Let\'s continue.'
            }
    
    def _generate_performance_feedback(
        self,
        interview_state: Dict[str, Any],
        language: str
    ) -> Dict[str, Any]:
        """
        Generate detailed performance feedback at the end of interview
        
        Requirement 7.5: Provide detailed feedback on performance
        """
        responses = interview_state['user_responses']
        topic = interview_state['topic']
        
        # Calculate statistics
        quality_scores = {'excellent': 4, 'good': 3, 'fair': 2, 'poor': 1}
        avg_score = sum(quality_scores.get(r['evaluation']['quality'], 2) for r in responses) / len(responses)
        
        excellent_count = sum(1 for r in responses if r['evaluation']['quality'] == 'excellent')
        good_count = sum(1 for r in responses if r['evaluation']['quality'] == 'good')
        fair_count = sum(1 for r in responses if r['evaluation']['quality'] == 'fair')
        poor_count = sum(1 for r in responses if r['evaluation']['quality'] == 'poor')
        
        hints_used = len(interview_state['hints_given'])
        
        prompt = f"""You are providing final feedback for a technical interview.

Interview Summary:
- Topic: {topic}
- Total Questions: {len(responses)}
- Performance Distribution:
  * Excellent: {excellent_count}
  * Good: {good_count}
  * Fair: {fair_count}
  * Poor: {poor_count}
- Hints Used: {hints_used}
- Average Score: {avg_score:.2f}/4.0

Question-by-Question Performance:
"""
        
        for i, resp in enumerate(responses, 1):
            prompt += f"\nQ{i} ({resp['evaluation'].get('quality', 'N/A')}): "
            strengths = resp['evaluation'].get('strengths', [])
            if strengths:
                prompt += f"Strengths: {', '.join(strengths[:2])}. "
            improvements = resp['evaluation'].get('improvements', [])
            if improvements:
                prompt += f"Improvements: {', '.join(improvements[:2])}"
        
        prompt += """

Generate comprehensive interview feedback including:
1. Overall Performance Summary (2-3 sentences)
2. Key Strengths (3-4 points)
3. Areas for Improvement (3-4 points)
4. Specific Topics to Study Further
5. Encouragement and Next Steps

Provide in JSON format:
{
    "overall_rating": "excellent|good|fair|needs_improvement",
    "summary": "Overall performance summary",
    "strengths": ["strength 1", "strength 2", "strength 3"],
    "improvements": ["area 1", "area 2", "area 3"],
    "study_topics": ["topic 1", "topic 2", "topic 3"],
    "encouragement": "Encouraging message and next steps"
}"""
        
        try:
            from bedrock_client import ModelType
            
            model_config = self.model_selector.select_model(
                query_type='interview',
                input_length=len(prompt),
                expected_output_length='long'
            )
            
            # Determine model type from model_id attribute
            if 'haiku' in model_config.model_id.lower():
                model_type = ModelType.HAIKU
            else:
                model_type = ModelType.SONNET
            
            response = self.bedrock_client.converse(
                prompt=prompt,
                model_type=model_type,
                max_tokens=2000,
                temperature=0.7
            )
            
            feedback_text = response['content']
            
            # Parse JSON
            try:
                json_start = feedback_text.find('{')
                json_end = feedback_text.rfind('}') + 1
                if json_start >= 0 and json_end > json_start:
                    feedback = json.loads(feedback_text[json_start:json_end])
                else:
                    raise ValueError("No JSON found")
            except:
                feedback = {
                    'overall_rating': 'good',
                    'summary': 'You demonstrated good problem-solving skills.',
                    'strengths': ['Attempted all questions', 'Showed understanding of concepts'],
                    'improvements': ['Practice more complex problems'],
                    'study_topics': [topic],
                    'encouragement': 'Keep practicing and you\'ll improve!'
                }
            
            # Add statistics
            feedback['statistics'] = {
                'total_questions': len(responses),
                'excellent': excellent_count,
                'good': good_count,
                'fair': fair_count,
                'poor': poor_count,
                'hints_used': hints_used,
                'average_score': round(avg_score, 2)
            }
            
            # Translate if needed
            if language != 'en':
                for key in ['summary', 'encouragement']:
                    if key in feedback:
                        feedback[key] = self.translate_client.translate_text(
                            text=feedback[key],
                            source_language='en',
                            target_language=language
                        )
            
            return feedback
            
        except Exception as e:
            logger.error(f"Error generating performance feedback: {e}")
            return {
                'overall_rating': 'good',
                'summary': 'Thank you for completing the interview.',
                'strengths': ['Completed all questions'],
                'improvements': ['Continue practicing'],
                'study_topics': [topic],
                'encouragement': 'Keep learning and improving!',
                'statistics': {
                    'total_questions': len(responses),
                    'hints_used': hints_used
                }
            }
    
    def _update_user_context_with_interview(
        self,
        user_id: str,
        interview_state: Dict[str, Any],
        performance_summary: Dict[str, Any]
    ) -> None:
        """Update user context with interview results"""
        try:
            context = self._get_user_context(user_id)
            
            # Add to interview history
            if 'interview_history' not in context:
                context['interview_history'] = []
            
            context['interview_history'].append({
                'interview_id': interview_state['interview_id'],
                'topic': interview_state['topic'],
                'date': interview_state['completed_at'],
                'rating': performance_summary['overall_rating'],
                'score': performance_summary['statistics']['average_score']
            })
            
            # Update weak areas based on improvements needed
            if 'weak_areas' not in context:
                context['weak_areas'] = []
            
            for topic in performance_summary.get('study_topics', []):
                if topic not in context['weak_areas']:
                    context['weak_areas'].append(topic)
            
            # Save updated context using save_user_context
            self.dynamodb_client.save_user_context(
                user_id=user_id,
                context_type='profile',
                context_data=context
            )
            
        except Exception as e:
            logger.error(f"Error updating user context: {e}")
