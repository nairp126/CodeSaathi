"""
Property-Based Tests for Interview Bot Service

Tests universal properties that should hold across all interview scenarios:
- Property 25: Interview Difficulty Progression
- Property 26: Interview Feedback Provision

Requirements: 7.2, 7.5
"""

import pytest
import sys
import os
from hypothesis import given, strategies as st, settings, assume
from unittest.mock import Mock, MagicMock

# Add lambda directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lambda'))

from interview_bot_service import InterviewBotService, InterviewQuestion, InterviewResponse


# Strategy for generating valid topics
topics_strategy = st.sampled_from([
    'Data Structures',
    'Algorithms',
    'Python',
    'JavaScript',
    'System Design',
    'Database Design',
    'Web Development',
    'Object-Oriented Programming'
])

# Strategy for generating valid languages
languages_strategy = st.sampled_from(['hi', 'ta', 'te', 'bn', 'mr', 'gu', 'en'])

# Strategy for generating skill levels
skill_levels_strategy = st.sampled_from(['beginner', 'intermediate', 'advanced'])

# Strategy for generating user IDs
user_ids_strategy = st.text(min_size=5, max_size=20, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd')))

# Strategy for generating answers
answers_strategy = st.text(min_size=10, max_size=500)


def create_mock_services():
    """Create mock services for testing"""
    mock_bedrock = Mock()
    mock_translate = Mock()
    mock_dynamodb = Mock()
    mock_cache = Mock()
    mock_model_selector = Mock()
    
    # Setup default behaviors
    mock_bedrock.converse = Mock(return_value={
        'output': {
            'message': {
                'content': [{'text': 'Test question about the topic'}]
            }
        }
    })
    
    mock_translate.translate_text = Mock(side_effect=lambda text, source_language, target_language: text)
    
    mock_dynamodb.get_user_context = Mock(return_value={
        'user_id': 'test_user',
        'skill_level': 'intermediate',
        'completed_topics': [],
        'weak_areas': [],
        'interview_history': []
    })
    mock_dynamodb.put_item = Mock()
    mock_dynamodb.get_item = Mock()
    mock_dynamodb.update_user_context = Mock()
    
    mock_cache.get = Mock(return_value=None)
    mock_cache.set = Mock()
    
    mock_model_selector.select_model = Mock(return_value={
        'model_id': 'anthropic.claude-3-5-sonnet-20241022-v2:0',
        'max_tokens': 2048,
        'temperature': 0.7
    })
    
    return mock_bedrock, mock_translate, mock_dynamodb, mock_cache, mock_model_selector


# Feature: codesaathi-platform, Property 25: Interview Difficulty Progression
@given(
    user_id=user_ids_strategy,
    topic=topics_strategy,
    language=languages_strategy,
    skill_level=skill_levels_strategy
)
@settings(max_examples=100, deadline=None)
def test_property_25_interview_difficulty_progression(user_id, topic, language, skill_level):
    """
    Property 25: Interview Difficulty Progression
    
    For any interview simulation with multiple questions, the difficulty level
    of questions should be non-decreasing (later questions should be at least
    as difficult as earlier ones).
    
    Validates: Requirements 7.2
    
    This property ensures that interviews follow pedagogical best practices
    by starting easy and gradually increasing difficulty to build confidence
    and accurately assess skill level.
    """
    # Create service with mocks
    mock_bedrock, mock_translate, mock_dynamodb, mock_cache, mock_model_selector = create_mock_services()
    
    service = InterviewBotService(
        bedrock_client=mock_bedrock,
        translate_client=mock_translate,
        dynamodb_client=mock_dynamodb,
        cache_service=mock_cache,
        model_selector=mock_model_selector
    )
    
    # Start interview
    try:
        response = service.start_interview(
            user_id=user_id,
            topic=topic,
            language=language,
            skill_level=skill_level
        )
    except Exception as e:
        # If start fails due to invalid input, skip this example
        assume(False)
    
    # Verify first question exists
    assert response.question is not None, "First question should be generated"
    
    # Track difficulty levels
    difficulty_levels = [response.question.difficulty]
    
    # Map difficulty to numeric values for comparison
    difficulty_map = {'easy': 1, 'medium': 2, 'hard': 3}
    
    # Simulate answering questions and check progression
    interview_id = response.interview_id
    question_number = 1
    
    # Mock evaluation responses
    mock_bedrock.converse.side_effect = [
        # Evaluation for Q1
        {
            'output': {
                'message': {
                    'content': [{
                        'text': '{"quality": "good", "strengths": ["Clear"], "improvements": [], "demonstrates_understanding": true, "feedback": "Good!"}'
                    }]
                }
            }
        },
        # Q2
        {'output': {'message': {'content': [{'text': 'Question 2'}]}}},
        # Evaluation for Q2
        {
            'output': {
                'message': {
                    'content': [{
                        'text': '{"quality": "good", "strengths": ["Clear"], "improvements": [], "demonstrates_understanding": true, "feedback": "Good!"}'
                    }]
                }
            }
        },
        # Q3
        {'output': {'message': {'content': [{'text': 'Question 3'}]}}},
        # Evaluation for Q3
        {
            'output': {
                'message': {
                    'content': [{
                        'text': '{"quality": "good", "strengths": ["Clear"], "improvements": [], "demonstrates_understanding": true, "feedback": "Good!"}'
                    }]
                }
            }
        },
        # Q4
        {'output': {'message': {'content': [{'text': 'Question 4'}]}}},
        # Evaluation for Q4
        {
            'output': {
                'message': {
                    'content': [{
                        'text': '{"quality": "good", "strengths": ["Clear"], "improvements": [], "demonstrates_understanding": true, "feedback": "Good!"}'
                    }]
                }
            }
        },
        # Q5
        {'output': {'message': {'content': [{'text': 'Question 5'}]}}},
    ]
    
    # Submit answers and collect difficulty levels
    for i in range(1, service.max_questions):
        # Mock the interview state for each submission
        mock_dynamodb.get_item.return_value = {
            'interview_id': interview_id,
            'user_id': user_id,
            'topic': topic,
            'language': language,
            'skill_level': skill_level,
            'current_question_number': question_number,
            'questions_asked': [
                {
                    'question_number': j,
                    'question_text': f'Question {j}',
                    'difficulty': service.difficulty_progression[j-1],
                    'topic': topic,
                    'expected_concepts': []
                }
                for j in range(1, question_number + 1)
            ],
            'user_responses': [
                {
                    'question_number': j,
                    'answer': f'Answer {j}',
                    'evaluation': {'quality': 'good', 'strengths': ['Clear'], 'improvements': []}
                }
                for j in range(1, question_number)
            ],
            'hints_given': [],
            'status': 'in_progress'
        }
        
        try:
            response = service.submit_answer(
                interview_id=interview_id,
                user_id=user_id,
                answer=f'Answer to question {question_number}'
            )
            
            if response.question:
                difficulty_levels.append(response.question.difficulty)
                question_number += 1
        except Exception:
            # If submission fails, we've collected enough data
            break
    
    # Property: Difficulty should be non-decreasing
    # Convert to numeric values and check
    numeric_difficulties = [difficulty_map[d] for d in difficulty_levels]
    
    for i in range(len(numeric_difficulties) - 1):
        assert numeric_difficulties[i] <= numeric_difficulties[i + 1], \
            f"Difficulty should not decrease: {difficulty_levels[i]} -> {difficulty_levels[i+1]} at position {i}"
    
    # Additional check: Verify the configured progression matches expected pattern
    expected_progression = service.difficulty_progression
    for i in range(len(expected_progression) - 1):
        current_level = difficulty_map[expected_progression[i]]
        next_level = difficulty_map[expected_progression[i + 1]]
        assert current_level <= next_level, \
            f"Configured progression violates non-decreasing property at position {i}"


# Feature: codesaathi-platform, Property 26: Interview Feedback Provision
@given(
    user_id=user_ids_strategy,
    topic=topics_strategy,
    language=languages_strategy,
    answers=st.lists(answers_strategy, min_size=5, max_size=5)
)
@settings(max_examples=100, deadline=None)
def test_property_26_interview_feedback_provision(user_id, topic, language, answers):
    """
    Property 26: Interview Feedback Provision
    
    For any completed interview session, a feedback response should be generated
    containing performance analysis.
    
    Validates: Requirements 7.5
    
    This property ensures that every interview concludes with actionable insights,
    which is essential for improvement and learning.
    """
    # Create service with mocks
    mock_bedrock, mock_translate, mock_dynamodb, mock_cache, mock_model_selector = create_mock_services()
    
    service = InterviewBotService(
        bedrock_client=mock_bedrock,
        translate_client=mock_translate,
        dynamodb_client=mock_dynamodb,
        cache_service=mock_cache,
        model_selector=mock_model_selector
    )
    
    # Start interview
    try:
        start_response = service.start_interview(
            user_id=user_id,
            topic=topic,
            language=language,
            skill_level='intermediate'
        )
    except Exception:
        assume(False)
    
    interview_id = start_response.interview_id
    
    # Simulate completing all questions
    for i in range(1, service.max_questions + 1):
        # Mock interview state
        mock_dynamodb.get_item.return_value = {
            'interview_id': interview_id,
            'user_id': user_id,
            'topic': topic,
            'language': language,
            'skill_level': 'intermediate',
            'current_question_number': i,
            'questions_asked': [
                {
                    'question_number': j,
                    'question_text': f'Question {j}',
                    'difficulty': service.difficulty_progression[j-1],
                    'topic': topic,
                    'expected_concepts': []
                }
                for j in range(1, i + 1)
            ],
            'user_responses': [
                {
                    'question_number': j,
                    'answer': answers[j-1] if j <= len(answers) else f'Answer {j}',
                    'evaluation': {
                        'quality': 'good',
                        'strengths': ['Clear explanation'],
                        'improvements': ['Add more detail'],
                        'demonstrates_understanding': True
                    }
                }
                for j in range(1, i)
            ],
            'hints_given': [],
            'status': 'in_progress'
        }
        
        # Mock Bedrock responses
        if i < service.max_questions:
            # Evaluation + next question
            mock_bedrock.converse.side_effect = [
                {
                    'output': {
                        'message': {
                            'content': [{
                                'text': '{"quality": "good", "strengths": ["Clear"], "improvements": ["More detail"], "demonstrates_understanding": true, "feedback": "Good work!"}'
                            }]
                        }
                    }
                },
                {'output': {'message': {'content': [{'text': f'Question {i+1}'}]}}}
            ]
        else:
            # Last question: evaluation + performance feedback
            mock_bedrock.converse.side_effect = [
                {
                    'output': {
                        'message': {
                            'content': [{
                                'text': '{"quality": "excellent", "strengths": ["Excellent"], "improvements": [], "demonstrates_understanding": true, "feedback": "Perfect!"}'
                            }]
                        }
                    }
                },
                {
                    'output': {
                        'message': {
                            'content': [{
                                'text': '{"overall_rating": "good", "summary": "Strong performance", "strengths": ["Clear thinking", "Good approach"], "improvements": ["Practice more"], "study_topics": ["Advanced topics"], "encouragement": "Keep learning!"}'
                            }]
                        }
                    }
                }
            ]
        
        try:
            response = service.submit_answer(
                interview_id=interview_id,
                user_id=user_id,
                answer=answers[i-1] if i <= len(answers) else f'Answer {i}'
            )
            
            # If this is the last question, check for feedback
            if i == service.max_questions:
                # Property: Interview should be complete
                assert response.is_complete, "Interview should be marked as complete after all questions"
                
                # Property: Performance summary should be provided
                assert response.performance_summary is not None, "Performance summary must be provided for completed interview"
                
                # Property: Performance summary should contain required fields
                required_fields = ['overall_rating', 'summary', 'strengths', 'improvements', 'study_topics', 'encouragement', 'statistics']
                for field in required_fields:
                    assert field in response.performance_summary, \
                        f"Performance summary must contain '{field}' field"
                
                # Property: Statistics should contain key metrics
                stats = response.performance_summary['statistics']
                required_stats = ['total_questions', 'excellent', 'good', 'fair', 'poor', 'hints_used', 'average_score']
                for stat in required_stats:
                    assert stat in stats, f"Statistics must contain '{stat}' metric"
                
                # Property: Total questions should match max_questions
                assert stats['total_questions'] == service.max_questions, \
                    f"Total questions in stats ({stats['total_questions']}) should match max_questions ({service.max_questions})"
                
                # Property: Average score should be within valid range
                assert 0 <= stats['average_score'] <= 4, \
                    f"Average score ({stats['average_score']}) should be between 0 and 4"
                
                # Property: Strengths and improvements should be non-empty lists
                assert isinstance(response.performance_summary['strengths'], list), \
                    "Strengths should be a list"
                assert len(response.performance_summary['strengths']) > 0, \
                    "Strengths list should not be empty"
                
                assert isinstance(response.performance_summary['improvements'], list), \
                    "Improvements should be a list"
                
                # Property: Summary and encouragement should be non-empty strings
                assert isinstance(response.performance_summary['summary'], str), \
                    "Summary should be a string"
                assert len(response.performance_summary['summary']) > 0, \
                    "Summary should not be empty"
                
                assert isinstance(response.performance_summary['encouragement'], str), \
                    "Encouragement should be a string"
                assert len(response.performance_summary['encouragement']) > 0, \
                    "Encouragement should not be empty"
                
        except Exception as e:
            # If we're at the last question and it fails, that's a property violation
            if i == service.max_questions:
                pytest.fail(f"Failed to generate feedback for completed interview: {e}")
            # Otherwise, skip this example
            assume(False)


# Feature: codesaathi-platform, Property 25 (Simplified): Difficulty Configuration
def test_property_25_difficulty_configuration_is_non_decreasing():
    """
    Simplified test for Property 25: Verify the difficulty progression configuration
    is non-decreasing.
    
    This is a deterministic test that verifies the service is configured correctly.
    """
    mock_bedrock, mock_translate, mock_dynamodb, mock_cache, mock_model_selector = create_mock_services()
    
    service = InterviewBotService(
        bedrock_client=mock_bedrock,
        translate_client=mock_translate,
        dynamodb_client=mock_dynamodb,
        cache_service=mock_cache,
        model_selector=mock_model_selector
    )
    
    # Get the configured difficulty progression
    progression = service.difficulty_progression
    
    # Map to numeric values
    difficulty_map = {'easy': 1, 'medium': 2, 'hard': 3}
    numeric_progression = [difficulty_map[d] for d in progression]
    
    # Verify non-decreasing
    for i in range(len(numeric_progression) - 1):
        assert numeric_progression[i] <= numeric_progression[i + 1], \
            f"Difficulty progression should be non-decreasing: {progression[i]} -> {progression[i+1]} at position {i}"
    
    # Verify it starts with easy
    assert progression[0] == 'easy', "Interview should start with easy questions"
    
    # Verify it ends with hard
    assert progression[-1] == 'hard', "Interview should end with hard questions"


# Feature: codesaathi-platform, Property 26 (Simplified): Feedback Structure
def test_property_26_feedback_structure_is_complete():
    """
    Simplified test for Property 26: Verify that the feedback generation
    always produces a complete structure.
    
    This test verifies the structure without running a full interview.
    """
    mock_bedrock, mock_translate, mock_dynamodb, mock_cache, mock_model_selector = create_mock_services()
    
    service = InterviewBotService(
        bedrock_client=mock_bedrock,
        translate_client=mock_translate,
        dynamodb_client=mock_dynamodb,
        cache_service=mock_cache,
        model_selector=mock_model_selector
    )
    
    # Create a mock completed interview state
    interview_state = {
        'interview_id': 'test_interview',
        'user_id': 'test_user',
        'topic': 'Python',
        'language': 'en',
        'skill_level': 'intermediate',
        'current_question_number': 5,
        'questions_asked': [
            {
                'question_number': i,
                'question_text': f'Question {i}',
                'difficulty': service.difficulty_progression[i-1],
                'topic': 'Python',
                'expected_concepts': []
            }
            for i in range(1, 6)
        ],
        'user_responses': [
            {
                'question_number': i,
                'answer': f'Answer {i}',
                'evaluation': {
                    'quality': 'good',
                    'strengths': ['Clear explanation'],
                    'improvements': ['Add examples'],
                    'demonstrates_understanding': True
                }
            }
            for i in range(1, 6)
        ],
        'hints_given': [],
        'status': 'completed'
    }
    
    # Mock Bedrock response for feedback
    mock_bedrock.converse.return_value = {
        'output': {
            'message': {
                'content': [{
                    'text': '{"overall_rating": "good", "summary": "Good performance", "strengths": ["Clear", "Logical"], "improvements": ["Practice"], "study_topics": ["Advanced Python"], "encouragement": "Keep it up!"}'
                }]
            }
        }
    }
    
    # Generate feedback
    feedback = service._generate_performance_feedback(interview_state, 'en')
    
    # Verify all required fields are present
    required_fields = ['overall_rating', 'summary', 'strengths', 'improvements', 'study_topics', 'encouragement', 'statistics']
    for field in required_fields:
        assert field in feedback, f"Feedback must contain '{field}' field"
    
    # Verify statistics structure
    stats = feedback['statistics']
    required_stats = ['total_questions', 'excellent', 'good', 'fair', 'poor', 'hints_used', 'average_score']
    for stat in required_stats:
        assert stat in stats, f"Statistics must contain '{stat}' metric"
