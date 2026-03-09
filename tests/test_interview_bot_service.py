"""
Unit tests for Interview Bot Service

Tests cover:
- Interview initialization
- Question generation with difficulty progression
- Answer evaluation
- Hint generation
- Performance feedback generation
- Multi-turn conversation handling
"""

import pytest
import json
import sys
import os
from unittest.mock import Mock, MagicMock, patch

# Add lambda directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lambda'))

from interview_bot_service import (
    InterviewBotService,
    InterviewQuestion,
    InterviewResponse
)


@pytest.fixture
def mock_bedrock_client():
    """Mock Bedrock client"""
    client = Mock()
    client.converse = Mock(return_value={
        'output': {
            'message': {
                'content': [{'text': 'What is a binary search tree?'}]
            }
        }
    })
    return client


@pytest.fixture
def mock_translate_client():
    """Mock Translate client"""
    client = Mock()
    client.translate_text = Mock(side_effect=lambda text, source_language, target_language: f"[{target_language}] {text}")
    return client


@pytest.fixture
def mock_dynamodb_client():
    """Mock DynamoDB client"""
    client = Mock()
    client.get_user_context = Mock(return_value={
        'user_id': 'test_user',
        'skill_level': 'intermediate',
        'completed_topics': [],
        'weak_areas': [],
        'interview_history': []
    })
    client.put_item = Mock()
    client.get_item = Mock()
    client.update_user_context = Mock()
    return client


@pytest.fixture
def mock_cache_service():
    """Mock Cache service"""
    service = Mock()
    service.get = Mock(return_value=None)
    service.set = Mock()
    return service


@pytest.fixture
def mock_model_selector():
    """Mock Model Selector"""
    selector = Mock()
    selector.select_model = Mock(return_value={
        'model_id': 'anthropic.claude-3-5-sonnet-20241022-v2:0',
        'max_tokens': 2048,
        'temperature': 0.7
    })
    return selector


@pytest.fixture
def interview_bot_service(
    mock_bedrock_client,
    mock_translate_client,
    mock_dynamodb_client,
    mock_cache_service,
    mock_model_selector
):
    """Create InterviewBotService instance with mocked dependencies"""
    return InterviewBotService(
        bedrock_client=mock_bedrock_client,
        translate_client=mock_translate_client,
        dynamodb_client=mock_dynamodb_client,
        cache_service=mock_cache_service,
        model_selector=mock_model_selector
    )


class TestInterviewInitialization:
    """Test interview start and initialization"""
    
    def test_start_interview_creates_interview_id(self, interview_bot_service):
        """Test that starting an interview creates a unique interview ID"""
        response = interview_bot_service.start_interview(
            user_id='test_user',
            topic='Data Structures',
            language='en',
            skill_level='intermediate'
        )
        
        assert response.interview_id.startswith('interview_')
        assert len(response.interview_id) > 10
        assert not response.is_complete
    
    def test_start_interview_generates_first_question(self, interview_bot_service):
        """Test that starting an interview generates the first question"""
        response = interview_bot_service.start_interview(
            user_id='test_user',
            topic='Python',
            language='en'
        )
        
        assert response.question is not None
        assert response.question.question_number == 1
        assert response.question.difficulty == 'easy'
        assert response.question.topic == 'Python'
    
    def test_start_interview_in_hindi(self, interview_bot_service, mock_translate_client):
        """Test starting interview in Hindi translates the question"""
        response = interview_bot_service.start_interview(
            user_id='test_user',
            topic='Algorithms',
            language='hi'
        )
        
        # Verify translation was called
        mock_translate_client.translate_text.assert_called()
        assert '[hi]' in response.question.question_text
    
    def test_start_interview_saves_state(self, interview_bot_service, mock_dynamodb_client):
        """Test that interview state is saved to DynamoDB"""
        response = interview_bot_service.start_interview(
            user_id='test_user',
            topic='System Design',
            language='en'
        )
        
        # Verify DynamoDB put_item was called
        assert mock_dynamodb_client.put_item.called
        call_args = mock_dynamodb_client.put_item.call_args
        assert call_args[1]['item']['interview_id'] == response.interview_id
        assert call_args[1]['item']['status'] == 'in_progress'
    
    def test_start_interview_invalid_language(self, interview_bot_service):
        """Test that invalid language raises error"""
        with pytest.raises(ValueError, match="language must be one of"):
            interview_bot_service.start_interview(
                user_id='test_user',
                topic='Python',
                language='invalid'
            )
    
    def test_start_interview_empty_user_id(self, interview_bot_service):
        """Test that empty user_id raises error"""
        with pytest.raises(ValueError, match="user_id must be a non-empty string"):
            interview_bot_service.start_interview(
                user_id='',
                topic='Python',
                language='en'
            )


class TestQuestionGeneration:
    """Test question generation and difficulty progression"""
    
    def test_difficulty_progression_configuration(self, interview_bot_service):
        """Test that difficulty progression is configured correctly"""
        assert interview_bot_service.max_questions == 5
        assert interview_bot_service.difficulty_progression == ['easy', 'easy', 'medium', 'medium', 'hard']
    
    def test_question_uses_sonnet_model(self, interview_bot_service, mock_model_selector):
        """Test that question generation uses appropriate model"""
        interview_bot_service.start_interview(
            user_id='test_user',
            topic='Algorithms',
            language='en'
        )
        
        # Verify model selector was called with interview type
        mock_model_selector.select_model.assert_called()
        call_args = mock_model_selector.select_model.call_args[1]
        assert call_args['query_type'] == 'interview'


class TestAnswerSubmission:
    """Test answer submission and evaluation"""
    
    def test_submit_answer_evaluates_response(self, interview_bot_service, mock_bedrock_client, mock_dynamodb_client):
        """Test that submitting an answer evaluates it"""
        # Setup: Start interview first
        start_response = interview_bot_service.start_interview(
            user_id='test_user',
            topic='Python',
            language='en'
        )
        
        # Mock interview state retrieval
        mock_dynamodb_client.get_item.return_value = {
            'interview_id': start_response.interview_id,
            'user_id': 'test_user',
            'topic': 'Python',
            'language': 'en',
            'skill_level': 'intermediate',
            'current_question_number': 1,
            'questions_asked': [{
                'question_number': 1,
                'question_text': 'What is a list in Python?',
                'difficulty': 'easy',
                'topic': 'Python',
                'expected_concepts': ['list', 'data structure']
            }],
            'user_responses': [],
            'hints_given': [],
            'status': 'in_progress'
        }
        
        # Mock evaluation response
        mock_bedrock_client.converse.return_value = {
            'output': {
                'message': {
                    'content': [{
                        'text': '{"quality": "good", "strengths": ["Clear explanation"], "improvements": ["Add examples"], "demonstrates_understanding": true, "feedback": "Good answer!"}'
                    }]
                }
            }
        }
        
        # Submit answer
        response = interview_bot_service.submit_answer(
            interview_id=start_response.interview_id,
            user_id='test_user',
            answer='A list is a mutable sequence in Python'
        )
        
        assert response.feedback is not None
        assert 'Good answer!' in response.feedback
    
    def test_submit_answer_generates_next_question(self, interview_bot_service, mock_dynamodb_client, mock_bedrock_client):
        """Test that submitting answer generates next question"""
        interview_id = 'interview_test123'
        
        # Mock interview state
        mock_dynamodb_client.get_item.return_value = {
            'interview_id': interview_id,
            'user_id': 'test_user',
            'topic': 'Algorithms',
            'language': 'en',
            'skill_level': 'intermediate',
            'current_question_number': 1,
            'questions_asked': [{
                'question_number': 1,
                'question_text': 'What is Big O notation?',
                'difficulty': 'easy',
                'topic': 'Algorithms',
                'expected_concepts': ['complexity']
            }],
            'user_responses': [],
            'hints_given': [],
            'status': 'in_progress'
        }
        
        # Mock evaluation and next question
        mock_bedrock_client.converse.side_effect = [
            # Evaluation response
            {
                'output': {
                    'message': {
                        'content': [{
                            'text': '{"quality": "good", "strengths": ["Good"], "improvements": [], "demonstrates_understanding": true, "feedback": "Well done!"}'
                        }]
                    }
                }
            },
            # Next question response
            {
                'output': {
                    'message': {
                        'content': [{'text': 'Explain time complexity of binary search'}]
                    }
                }
            }
        ]
        
        response = interview_bot_service.submit_answer(
            interview_id=interview_id,
            user_id='test_user',
            answer='Big O notation describes algorithm complexity'
        )
        
        assert response.question is not None
        assert response.question.question_number == 2
        assert response.question.difficulty == 'easy'  # Second question is still easy
    
    def test_submit_answer_completes_interview_after_max_questions(self, interview_bot_service, mock_dynamodb_client, mock_bedrock_client):
        """Test that interview completes after max questions"""
        interview_id = 'interview_test123'
        
        # Mock interview state at last question
        mock_dynamodb_client.get_item.return_value = {
            'interview_id': interview_id,
            'user_id': 'test_user',
            'topic': 'Python',
            'language': 'en',
            'skill_level': 'intermediate',
            'current_question_number': 5,  # Last question
            'questions_asked': [
                {'question_number': i, 'question_text': f'Q{i}', 'difficulty': 'easy', 'topic': 'Python', 'expected_concepts': []}
                for i in range(1, 6)
            ],
            'user_responses': [
                {'question_number': i, 'answer': f'A{i}', 'evaluation': {'quality': 'good'}}
                for i in range(1, 5)
            ],
            'hints_given': [],
            'status': 'in_progress'
        }
        
        # Mock evaluation and feedback
        mock_bedrock_client.converse.side_effect = [
            # Evaluation
            {
                'output': {
                    'message': {
                        'content': [{
                            'text': '{"quality": "good", "strengths": ["Good"], "improvements": [], "demonstrates_understanding": true, "feedback": "Great!"}'
                        }]
                    }
                }
            },
            # Performance feedback
            {
                'output': {
                    'message': {
                        'content': [{
                            'text': '{"overall_rating": "good", "summary": "Good performance", "strengths": ["Clear thinking"], "improvements": ["Practice more"], "study_topics": ["Python"], "encouragement": "Keep it up!"}'
                        }]
                    }
                }
            }
        ]
        
        response = interview_bot_service.submit_answer(
            interview_id=interview_id,
            user_id='test_user',
            answer='Final answer'
        )
        
        assert response.is_complete
        assert response.performance_summary is not None
        assert 'statistics' in response.performance_summary


class TestHintGeneration:
    """Test hint generation"""
    
    def test_request_hint_provides_hint(self, interview_bot_service, mock_dynamodb_client, mock_bedrock_client):
        """Test that requesting hint provides helpful hint"""
        interview_id = 'interview_test123'
        
        # Mock interview state
        mock_dynamodb_client.get_item.return_value = {
            'interview_id': interview_id,
            'user_id': 'test_user',
            'topic': 'Algorithms',
            'language': 'en',
            'skill_level': 'intermediate',
            'current_question_number': 2,
            'questions_asked': [
                {'question_number': 1, 'question_text': 'Q1', 'difficulty': 'easy', 'topic': 'Algorithms', 'expected_concepts': []},
                {'question_number': 2, 'question_text': 'Implement binary search', 'difficulty': 'medium', 'topic': 'Algorithms', 'expected_concepts': ['search']}
            ],
            'user_responses': [
                {'question_number': 1, 'answer': 'A1', 'evaluation': {'quality': 'good'}}
            ],
            'hints_given': [],
            'status': 'in_progress'
        }
        
        # Mock hint response
        mock_bedrock_client.converse.return_value = {
            'output': {
                'message': {
                    'content': [{'text': 'Think about dividing the search space in half'}]
                }
            }
        }
        
        response = interview_bot_service.submit_answer(
            interview_id=interview_id,
            user_id='test_user',
            answer='',
            request_hint=True
        )
        
        assert response.hint is not None
        assert 'dividing' in response.hint.lower() or 'half' in response.hint.lower()
        assert response.question is None  # No new question when requesting hint
        assert not response.is_complete
    
    def test_hint_does_not_advance_question(self, interview_bot_service, mock_dynamodb_client, mock_bedrock_client):
        """Test that requesting hint doesn't advance to next question"""
        interview_id = 'interview_test123'
        
        mock_dynamodb_client.get_item.return_value = {
            'interview_id': interview_id,
            'user_id': 'test_user',
            'topic': 'Python',
            'language': 'en',
            'skill_level': 'intermediate',
            'current_question_number': 1,
            'questions_asked': [
                {'question_number': 1, 'question_text': 'Q1', 'difficulty': 'easy', 'topic': 'Python', 'expected_concepts': []}
            ],
            'user_responses': [],
            'hints_given': [],
            'status': 'in_progress'
        }
        
        mock_bedrock_client.converse.return_value = {
            'output': {
                'message': {
                    'content': [{'text': 'Hint: Consider the data type'}]
                }
            }
        }
        
        response = interview_bot_service.submit_answer(
            interview_id=interview_id,
            user_id='test_user',
            answer='',
            request_hint=True
        )
        
        # Verify state was saved with hint but question number unchanged
        save_calls = mock_dynamodb_client.put_item.call_args_list
        last_save = save_calls[-1][1]['item']
        assert last_save['current_question_number'] == 1
        assert len(last_save['hints_given']) == 1


class TestPerformanceFeedback:
    """Test performance feedback generation"""
    
    def test_performance_feedback_includes_statistics(self, interview_bot_service, mock_dynamodb_client, mock_bedrock_client):
        """Test that performance feedback includes statistics"""
        interview_id = 'interview_test123'
        
        # Mock completed interview state
        mock_dynamodb_client.get_item.return_value = {
            'interview_id': interview_id,
            'user_id': 'test_user',
            'topic': 'Data Structures',
            'language': 'en',
            'skill_level': 'intermediate',
            'current_question_number': 5,
            'questions_asked': [
                {'question_number': i, 'question_text': f'Q{i}', 'difficulty': 'easy', 'topic': 'Data Structures', 'expected_concepts': []}
                for i in range(1, 6)
            ],
            'user_responses': [
                {'question_number': 1, 'answer': 'A1', 'evaluation': {'quality': 'excellent', 'strengths': ['Clear'], 'improvements': []}},
                {'question_number': 2, 'answer': 'A2', 'evaluation': {'quality': 'good', 'strengths': ['Good'], 'improvements': []}},
                {'question_number': 3, 'answer': 'A3', 'evaluation': {'quality': 'fair', 'strengths': ['OK'], 'improvements': ['More detail']}},
                {'question_number': 4, 'answer': 'A4', 'evaluation': {'quality': 'good', 'strengths': ['Good'], 'improvements': []}},
            ],
            'hints_given': [{'question_number': 3, 'hint': 'Think about it'}],
            'status': 'in_progress'
        }
        
        # Mock responses
        mock_bedrock_client.converse.side_effect = [
            # Evaluation for last answer
            {
                'output': {
                    'message': {
                        'content': [{
                            'text': '{"quality": "excellent", "strengths": ["Excellent"], "improvements": [], "demonstrates_understanding": true, "feedback": "Perfect!"}'
                        }]
                    }
                }
            },
            # Performance feedback
            {
                'output': {
                    'message': {
                        'content': [{
                            'text': '{"overall_rating": "good", "summary": "Strong performance overall", "strengths": ["Clear communication", "Good understanding"], "improvements": ["Practice complex problems"], "study_topics": ["Advanced data structures"], "encouragement": "You\'re doing great!"}'
                        }]
                    }
                }
            }
        ]
        
        response = interview_bot_service.submit_answer(
            interview_id=interview_id,
            user_id='test_user',
            answer='Final answer'
        )
        
        assert response.is_complete
        assert response.performance_summary is not None
        
        stats = response.performance_summary['statistics']
        assert stats['total_questions'] == 5
        assert stats['excellent'] == 2  # Including the last answer
        assert stats['good'] == 2
        assert stats['fair'] == 1
        assert stats['hints_used'] == 1
        assert 'average_score' in stats


class TestErrorHandling:
    """Test error handling"""
    
    def test_invalid_interview_id(self, interview_bot_service, mock_dynamodb_client):
        """Test that invalid interview ID raises error"""
        mock_dynamodb_client.get_item.return_value = None
        
        with pytest.raises(ValueError, match="Interview .* not found"):
            interview_bot_service.submit_answer(
                interview_id='invalid_id',
                user_id='test_user',
                answer='Some answer'
            )
    
    def test_wrong_user_for_interview(self, interview_bot_service, mock_dynamodb_client):
        """Test that accessing another user's interview raises error"""
        mock_dynamodb_client.get_item.return_value = {
            'interview_id': 'interview_123',
            'user_id': 'other_user',
            'status': 'in_progress'
        }
        
        with pytest.raises(ValueError, match="Interview does not belong to this user"):
            interview_bot_service.submit_answer(
                interview_id='interview_123',
                user_id='test_user',
                answer='Some answer'
            )
    
    def test_submit_to_completed_interview(self, interview_bot_service, mock_dynamodb_client):
        """Test that submitting to completed interview raises error"""
        mock_dynamodb_client.get_item.return_value = {
            'interview_id': 'interview_123',
            'user_id': 'test_user',
            'status': 'completed'
        }
        
        with pytest.raises(ValueError, match="Interview already completed"):
            interview_bot_service.submit_answer(
                interview_id='interview_123',
                user_id='test_user',
                answer='Some answer'
            )


class TestMultilingualSupport:
    """Test multilingual interview support"""
    
    def test_interview_in_hindi(self, interview_bot_service, mock_translate_client):
        """Test conducting interview in Hindi"""
        response = interview_bot_service.start_interview(
            user_id='test_user',
            topic='Python',
            language='hi'
        )
        
        # Verify translation was called
        assert mock_translate_client.translate_text.called
        assert '[hi]' in response.question.question_text
    
    def test_feedback_translated_to_target_language(self, interview_bot_service, mock_dynamodb_client, mock_bedrock_client, mock_translate_client):
        """Test that feedback is translated to user's language"""
        interview_id = 'interview_test123'
        
        mock_dynamodb_client.get_item.return_value = {
            'interview_id': interview_id,
            'user_id': 'test_user',
            'topic': 'Python',
            'language': 'ta',  # Tamil
            'skill_level': 'intermediate',
            'current_question_number': 1,
            'questions_asked': [
                {'question_number': 1, 'question_text': 'Q1', 'difficulty': 'easy', 'topic': 'Python', 'expected_concepts': []}
            ],
            'user_responses': [],
            'hints_given': [],
            'status': 'in_progress'
        }
        
        mock_bedrock_client.converse.side_effect = [
            # Evaluation
            {
                'output': {
                    'message': {
                        'content': [{
                            'text': '{"quality": "good", "strengths": ["Good"], "improvements": [], "demonstrates_understanding": true, "feedback": "Well done!"}'
                        }]
                    }
                }
            },
            # Next question
            {
                'output': {
                    'message': {
                        'content': [{'text': 'Next question'}]
                    }
                }
            }
        ]
        
        response = interview_bot_service.submit_answer(
            interview_id=interview_id,
            user_id='test_user',
            answer='My answer'
        )
        
        # Verify feedback was translated
        assert '[ta]' in response.feedback
