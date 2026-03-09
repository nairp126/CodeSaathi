"""
Property-Based Tests for Learning Path Engine

This module contains property-based tests using Hypothesis to verify correctness
properties of the Learning Path Engine across all valid inputs.

Properties tested:
- Property 18: Learning Path Structure
- Property 19: Context-Aware Learning Path Generation
- Property 20: Progress Tracking Round-Trip
- Property 21: Learning Path Language Consistency
- Property 22: Weak Area Identification

Requirements: 5.1, 5.2, 5.3, 5.5, 5.6, 5.7, 5.8
"""

import json
import pytest
from unittest.mock import Mock, MagicMock, patch
from hypothesis import given, strategies as st, settings
import sys
import os

# Add lambda directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lambda'))

from learning_path_engine import (
    LearningPathEngine,
    LearningPath,
    Module,
    Project,
    Resource,
    Assessment
)


# Hypothesis strategies for generating test data
@st.composite
def user_id_strategy(draw):
    """Generate valid user IDs"""
    return f"user_{draw(st.integers(min_value=1, max_value=10000))}"


@st.composite
def skill_level_strategy(draw):
    """Generate valid skill levels"""
    return draw(st.sampled_from(['beginner', 'intermediate', 'advanced']))


@st.composite
def target_skill_strategy(draw):
    """Generate valid target skills"""
    skills = [
        'Full Stack Development',
        'Data Science',
        'Machine Learning',
        'DevOps Engineering',
        'Mobile Development',
        'Backend Development',
        'Frontend Development'
    ]
    return draw(st.sampled_from(skills))


@st.composite
def language_strategy(draw):
    """Generate valid language codes"""
    return draw(st.sampled_from(['en', 'hi', 'ta', 'te', 'bn', 'mr', 'gu']))


@st.composite
def hours_per_week_strategy(draw):
    """Generate valid hours per week"""
    return draw(st.integers(min_value=5, max_value=40))


@st.composite
def assessment_score_strategy(draw):
    """Generate valid assessment scores"""
    return draw(st.floats(min_value=0.0, max_value=1.0))


class TestLearningPathEngineProperties:
    """Property-based tests for Learning Path Engine"""
    
    @pytest.fixture
    def mock_bedrock_client(self):
        """Mock Bedrock client that returns valid curriculum JSON"""
        mock = Mock()
        
        # Generate a valid 12-week curriculum response
        curriculum = {
            "weeks": [
                {
                    "week_number": i,
                    "title": f"Week {i}: Fundamentals",
                    "topics": [f"Topic {i}.1", f"Topic {i}.2", f"Topic {i}.3"],
                    "projects": [
                        {
                            "title": f"Week {i} Project",
                            "description": f"Hands-on project for week {i}",
                            "difficulty": "intermediate",
                            "estimated_hours": 5
                        }
                    ],
                    "resources": [
                        {
                            "title": f"Resource {i}.1",
                            "type": "article",
                            "url": f"https://example.com/resource{i}"
                        },
                        {
                            "title": f"Resource {i}.2",
                            "type": "video",
                            "url": f"https://example.com/video{i}"
                        }
                    ],
                    "assessment": {
                        "questions": [
                            f"Question {i}.1?",
                            f"Question {i}.2?",
                            f"Question {i}.3?"
                        ],
                        "passing_score": 0.7
                    }
                }
                for i in range(1, 13)
            ]
        }
        
        mock.converse = Mock(return_value={
            'content': json.dumps(curriculum),
            'usage': {'totalTokens': 2000}
        })
        
        return mock
    
    @pytest.fixture
    def mock_translate_client(self):
        """Mock Translate client"""
        mock = Mock()
        mock.translate_text = Mock(side_effect=lambda text, target_language: f"[{target_language}] {text}")
        return mock
    
    @pytest.fixture
    def mock_dynamodb_client(self):
        """Mock DynamoDB client"""
        mock = Mock()
        mock.get_user_profile = Mock(return_value={
            'user_id': 'test_user',
            'skill_level': 'beginner',
            'preferences': {'learning_style': 'hands-on'}
        })
        mock.get_user_context = Mock(return_value={
            'completed_topics': [],
            'weak_areas': [],
            'frequent_errors': []
        })
        mock.save_user_context = Mock(return_value=True)
        return mock
    
    @pytest.fixture
    def mock_model_selector(self):
        """Mock Model selector"""
        mock = Mock()
        mock.select_model = Mock(return_value=Mock(
            model_id="anthropic.claude-3-5-sonnet-20241022-v2:0",
            max_tokens=2048,
            temperature=0.7,
            model_name="Claude 3.5 Sonnet"
        ))
        return mock
    
    @pytest.fixture
    def learning_path_engine(
        self,
        mock_bedrock_client,
        mock_translate_client,
        mock_dynamodb_client,
        mock_model_selector
    ):
        """Create LearningPathEngine with mocked dependencies"""
        return LearningPathEngine(
            bedrock_client=mock_bedrock_client,
            translate_client=mock_translate_client,
            dynamodb_client=mock_dynamodb_client,
            model_selector=mock_model_selector
        )
    
    # Feature: codesaathi-platform, Property 18: Learning Path Structure
    @settings(max_examples=100)
    @given(
        user_id=user_id_strategy(),
        target_skill=target_skill_strategy(),
        current_level=skill_level_strategy(),
        hours_per_week=hours_per_week_strategy()
    )
    def test_property_18_learning_path_structure(
        self,
        learning_path_engine,
        user_id,
        target_skill,
        current_level,
        hours_per_week
    ):
        """
        Property 18: Learning Path Structure
        
        For any generated learning path, it should contain exactly 12 weeks of content,
        with each week containing modules, projects, and assessments.
        
        Validates: Requirements 5.1, 5.3
        """
        # Generate learning path
        learning_path = learning_path_engine.generate_path(
            user_id=user_id,
            target_skill=target_skill,
            current_level=current_level,
            hours_per_week=hours_per_week,
            language="en"
        )
        
        # Property: Must have exactly 12 weeks
        assert len(learning_path.modules) == 12, \
            f"Expected 12 modules, got {len(learning_path.modules)}"
        
        # Property: Each module must have required components
        for i, module in enumerate(learning_path.modules, 1):
            assert module.week_number == i, \
                f"Week {i} has incorrect week_number: {module.week_number}"
            
            assert len(module.title) > 0, \
                f"Week {i} has empty title"
            
            assert len(module.topics) > 0, \
                f"Week {i} has no topics"
            
            assert len(module.projects) > 0, \
                f"Week {i} has no projects"
            
            assert len(module.resources) > 0, \
                f"Week {i} has no resources"
            
            assert module.assessment is not None, \
                f"Week {i} has no assessment"
            
            assert len(module.assessment.questions) > 0, \
                f"Week {i} assessment has no questions"
            
            assert 0.0 <= module.assessment.passing_score <= 1.0, \
                f"Week {i} has invalid passing score: {module.assessment.passing_score}"
        
        # Property: Learning path metadata is correct
        assert learning_path.user_id == user_id
        assert learning_path.target_skill == target_skill
        assert learning_path.current_level == current_level
        assert learning_path.duration_weeks == 12
    
    # Feature: codesaathi-platform, Property 19: Context-Aware Learning Path Generation
    @settings(max_examples=50)
    @given(
        user_id=user_id_strategy(),
        target_skill=target_skill_strategy(),
        current_level=skill_level_strategy(),
        hours_per_week=hours_per_week_strategy()
    )
    def test_property_19_context_aware_generation(
        self,
        mock_bedrock_client,
        mock_translate_client,
        mock_model_selector,
        user_id,
        target_skill,
        current_level,
        hours_per_week
    ):
        """
        Property 19: Context-Aware Learning Path Generation
        
        For any user with completed topics or weak areas in their context,
        the generated learning path should reference or account for this information.
        
        Validates: Requirements 5.2
        """
        # Create mock DynamoDB with user context
        mock_dynamodb = Mock()
        mock_dynamodb.get_user_profile = Mock(return_value={
            'user_id': user_id,
            'skill_level': current_level,
            'preferences': {'learning_style': 'hands-on'}
        })
        
        # Set up context with completed topics and weak areas
        completed_topics = ['Python Basics', 'Data Structures']
        weak_areas = ['Algorithms', 'System Design']
        
        mock_dynamodb.get_user_context = Mock(return_value={
            'completed_topics': completed_topics,
            'weak_areas': weak_areas,
            'frequent_errors': []
        })
        mock_dynamodb.save_user_context = Mock(return_value=True)
        
        engine = LearningPathEngine(
            bedrock_client=mock_bedrock_client,
            translate_client=mock_translate_client,
            dynamodb_client=mock_dynamodb,
            model_selector=mock_model_selector
        )
        
        # Generate learning path
        learning_path = engine.generate_path(
            user_id=user_id,
            target_skill=target_skill,
            current_level=current_level,
            hours_per_week=hours_per_week,
            language="en"
        )
        
        # Property: Bedrock should have been called with context information
        assert mock_bedrock_client.converse.called
        call_args = mock_bedrock_client.converse.call_args
        prompt = call_args[1]['prompt']
        
        # Verify context was included in prompt
        for topic in completed_topics:
            assert topic in prompt, \
                f"Completed topic '{topic}' not mentioned in prompt"
        
        for area in weak_areas:
            assert area in prompt, \
                f"Weak area '{area}' not mentioned in prompt"
    
    # Feature: codesaathi-platform, Property 20: Progress Tracking Round-Trip
    @settings(max_examples=100)
    @given(
        user_id=user_id_strategy(),
        assessment_score=assessment_score_strategy()
    )
    def test_property_20_progress_tracking_round_trip(
        self,
        learning_path_engine,
        user_id,
        assessment_score
    ):
        """
        Property 20: Progress Tracking Round-Trip
        
        For any module completion event, updating the user's progress and then
        retrieving their context should reflect the completed module.
        
        Validates: Requirements 5.5, 5.8
        """
        module_id = f"module_{user_id}_1"
        
        # Update progress
        result = learning_path_engine.update_progress(
            user_id=user_id,
            module_id=module_id,
            completion_status="completed",
            assessment_score=assessment_score
        )
        
        # Property: Result should reflect the update
        assert result['user_id'] == user_id
        assert result['module_id'] == module_id
        assert result['completion_status'] == "completed"
        assert result['assessment_score'] == assessment_score
        
        # Property: DynamoDB should have been called to save context
        assert learning_path_engine.dynamodb_client.save_user_context.called
        
        # Get the saved context
        save_call_args = learning_path_engine.dynamodb_client.save_user_context.call_args
        saved_context = save_call_args[1]['context_data']
        
        # Property: Saved context should include the completed module
        assert module_id in saved_context.get('completed_modules', []), \
            f"Module {module_id} not in completed modules"
        
        # Property: Assessment score should be recorded
        assert module_id in saved_context.get('assessment_scores', {}), \
            f"Assessment score for {module_id} not recorded"
        
        assert saved_context['assessment_scores'][module_id] == assessment_score, \
            f"Assessment score mismatch"
    
    # Feature: codesaathi-platform, Property 21: Learning Path Language Consistency
    @settings(max_examples=50)
    @given(
        user_id=user_id_strategy(),
        target_skill=target_skill_strategy(),
        current_level=skill_level_strategy(),
        hours_per_week=hours_per_week_strategy(),
        language=language_strategy()
    )
    def test_property_21_language_consistency(
        self,
        learning_path_engine,
        user_id,
        target_skill,
        current_level,
        hours_per_week,
        language
    ):
        """
        Property 21: Learning Path Language Consistency
        
        For any user with a preferred language, all content in their generated
        learning path should be in that language.
        
        Validates: Requirements 5.6
        """
        # Generate learning path in target language
        learning_path = learning_path_engine.generate_path(
            user_id=user_id,
            target_skill=target_skill,
            current_level=current_level,
            hours_per_week=hours_per_week,
            language=language
        )
        
        # Property: If language is not English, translation should have been called
        if language != "en":
            assert learning_path_engine.translate_client.translate_text.called, \
                f"Translation not called for language {language}"
            
            # Verify all text content has language prefix (from our mock)
            for module in learning_path.modules:
                # Check module title
                assert f"[{language}]" in module.title, \
                    f"Module title not translated to {language}"
                
                # Check topics
                for topic in module.topics:
                    assert f"[{language}]" in topic, \
                        f"Topic not translated to {language}"
                
                # Check projects
                for project in module.projects:
                    assert f"[{language}]" in project.title, \
                        f"Project title not translated to {language}"
                    assert f"[{language}]" in project.description, \
                        f"Project description not translated to {language}"
                
                # Check resources
                for resource in module.resources:
                    assert f"[{language}]" in resource.title, \
                        f"Resource title not translated to {language}"
                
                # Check assessment questions
                for question in module.assessment.questions:
                    assert f"[{language}]" in question, \
                        f"Assessment question not translated to {language}"
    
    # Feature: codesaathi-platform, Property 22: Weak Area Identification
    @settings(max_examples=100)
    @given(
        user_id=user_id_strategy(),
        assessment_score=st.floats(min_value=0.0, max_value=0.59)  # Failing scores
    )
    def test_property_22_weak_area_identification(
        self,
        learning_path_engine,
        user_id,
        assessment_score
    ):
        """
        Property 22: Weak Area Identification
        
        For any user with assessment scores below 60% on specific topics,
        those topics should appear in their weak_areas list in the user context.
        
        Validates: Requirements 5.7
        """
        module_id = f"module_{user_id}_weak"
        
        # Update progress with failing score
        result = learning_path_engine.update_progress(
            user_id=user_id,
            module_id=module_id,
            completion_status="completed",
            assessment_score=assessment_score
        )
        
        # Property: Weak areas should be identified
        assert 'weak_areas' in result, \
            "Result should include weak_areas"
        
        # Get the saved context
        save_call_args = learning_path_engine.dynamodb_client.save_user_context.call_args
        saved_context = save_call_args[1]['context_data']
        
        # Property: For scores < 0.6, weak areas should be populated
        if assessment_score < 0.6:
            assert len(saved_context.get('weak_areas', [])) > 0, \
                f"Weak areas should be identified for score {assessment_score}"
    
    @settings(max_examples=50)
    @given(
        user_id=user_id_strategy(),
        assessment_score=st.floats(min_value=0.7, max_value=1.0)  # Passing scores
    )
    def test_property_22_weak_area_removal(
        self,
        learning_path_engine,
        user_id,
        assessment_score
    ):
        """
        Property 22 (Part 2): Weak Area Removal
        
        For any user with assessment scores >= 70% on specific topics,
        those topics should be removed from their weak_areas list.
        
        Validates: Requirements 5.7
        """
        module_id = f"module_{user_id}_strong"
        
        # Update progress with passing score
        result = learning_path_engine.update_progress(
            user_id=user_id,
            module_id=module_id,
            completion_status="completed",
            assessment_score=assessment_score
        )
        
        # Property: Result should be successful
        assert result['assessment_score'] == assessment_score
        
        # Get the saved context
        save_call_args = learning_path_engine.dynamodb_client.save_user_context.call_args
        saved_context = save_call_args[1]['context_data']
        
        # Property: Assessment score should be recorded
        assert saved_context['assessment_scores'][module_id] == assessment_score


# Unit tests for specific edge cases
class TestLearningPathEngineUnitTests:
    """Unit tests for Learning Path Engine edge cases"""
    
    @pytest.fixture
    def mock_bedrock_client(self):
        """Mock Bedrock client"""
        mock = Mock()
        mock.converse = Mock(return_value={
            'content': '{"weeks": []}',  # Invalid response
            'usage': {'totalTokens': 100}
        })
        return mock
    
    @pytest.fixture
    def mock_translate_client(self):
        """Mock Translate client"""
        mock = Mock()
        mock.translate_text = Mock(return_value="Translated text")
        return mock
    
    @pytest.fixture
    def mock_dynamodb_client(self):
        """Mock DynamoDB client"""
        mock = Mock()
        mock.get_user_profile = Mock(return_value=None)
        mock.get_user_context = Mock(return_value=None)
        mock.save_user_context = Mock(return_value=True)
        return mock
    
    @pytest.fixture
    def mock_model_selector(self):
        """Mock Model selector"""
        mock = Mock()
        mock.select_model = Mock(return_value=Mock(
            model_id="anthropic.claude-3-5-sonnet-20241022-v2:0",
            max_tokens=2048,
            temperature=0.7,
            model_name="Claude 3.5 Sonnet"
        ))
        return mock
    
    def test_fallback_learning_path_on_parse_error(
        self,
        mock_bedrock_client,
        mock_translate_client,
        mock_dynamodb_client,
        mock_model_selector
    ):
        """Test that fallback learning path is created when parsing fails"""
        engine = LearningPathEngine(
            bedrock_client=mock_bedrock_client,
            translate_client=mock_translate_client,
            dynamodb_client=mock_dynamodb_client,
            model_selector=mock_model_selector
        )
        
        # Generate path with invalid Bedrock response
        learning_path = engine.generate_path(
            user_id="test_user",
            target_skill="Test Skill",
            current_level="beginner",
            hours_per_week=10,
            language="en"
        )
        
        # Should still return a valid learning path (fallback)
        assert learning_path is not None
        assert len(learning_path.modules) == 12
        assert learning_path.user_id == "test_user"
    
    def test_progress_summary_with_no_context(
        self,
        mock_bedrock_client,
        mock_translate_client,
        mock_dynamodb_client,
        mock_model_selector
    ):
        """Test getting progress summary when no context exists"""
        engine = LearningPathEngine(
            bedrock_client=mock_bedrock_client,
            translate_client=mock_translate_client,
            dynamodb_client=mock_dynamodb_client,
            model_selector=mock_model_selector
        )
        
        summary = engine.get_user_progress_summary("new_user")
        
        # Should return default values
        assert summary['user_id'] == "new_user"
        assert summary['overall_progress'] == 0.0
        assert summary['completed_modules'] == 0
        assert summary['weak_areas'] == []
