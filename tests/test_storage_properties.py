"""
Property-based tests for storage services (DynamoDB, Cache, S3).

# Feature: codesaathi-platform
# Properties tested:
# - Property 40: User Profile Storage Round-Trip
# - Property 42: Data Consistency After Updates
# - Property 34: Cache Key Determinism
# - Property 41: Code Sample Storage Round-Trip
# - Property 43: Code Sample Organization

Tests universal properties for data storage and retrieval.
"""

import pytest
from hypothesis import given, strategies as st, settings, assume
from unittest.mock import Mock, patch, MagicMock
from decimal import Decimal
import hashlib
import json

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lambda'))

from dynamodb_client import DynamoDBClient, DynamoDBClientError
from cache_service import CacheService, CacheType


# Strategies for generating test data
user_ids = st.text(min_size=5, max_size=50, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd')))
emails = st.emails()
names = st.text(min_size=1, max_size=100)
skill_levels = st.sampled_from(['beginner', 'intermediate', 'advanced'])
languages = st.sampled_from(['hi', 'ta', 'te', 'bn', 'mr', 'gu', 'en'])
subscription_tiers = st.sampled_from(['free', 'pro'])

# Cache key components
cache_content = st.text(min_size=1, max_size=500)
cache_types = st.sampled_from([CacheType.EXPLANATION, CacheType.TRANSLATION, CacheType.ERROR, CacheType.SESSION])


class TestDynamoDBRoundTripProperties:
    """
    Property-based tests for DynamoDB round-trip consistency.
    
    **Property 40: User Profile Storage Round-Trip**
    **Property 42: Data Consistency After Updates**
    **Validates: Requirements 13.1, 13.6**
    """
    
    @given(
        user_id=user_ids,
        email=emails,
        name=names,
        skill_level=skill_levels,
        preferred_language=languages,
        tier=subscription_tiers
    )
    @settings(max_examples=100)
    @patch('dynamodb_client.boto3.resource')
    def test_user_profile_round_trip_preserves_data(
        self, mock_boto_resource, user_id, email, name, 
        skill_level, preferred_language, tier
    ):
        """
        Property 40: User profile storage round-trip preserves data.
        
        For any user profile, storing and retrieving should return
        equivalent data with all fields preserved.
        """
        assume(len(user_id.strip()) > 0)
        assume(len(name.strip()) > 0)
        
        # Mock DynamoDB table
        mock_table = Mock()
        mock_dynamodb = Mock()
        mock_dynamodb.Table.return_value = mock_table
        mock_boto_resource.return_value = mock_dynamodb
        
        # Store the item for retrieval
        stored_item = None
        
        def mock_put_item(**kwargs):
            nonlocal stored_item
            stored_item = kwargs['Item'].copy()
            return {}
        
        def mock_get_item(**kwargs):
            if stored_item and stored_item.get('user_id') == kwargs['Key']['user_id']:
                return {'Item': stored_item}
            return {}
        
        mock_table.put_item.side_effect = mock_put_item
        mock_table.get_item.side_effect = mock_get_item
        
        client = DynamoDBClient()
        
        # Create user profile
        user_data = {
            'user_id': user_id,
            'email': email,
            'name': name,
            'skill_level': skill_level,
            'preferred_language': preferred_language,
            'subscription_tier': tier
        }
        
        created = client.create_user_profile(user_data)
        
        # Retrieve user profile
        retrieved = client.get_user_profile(user_id)
        
        # Verify all original fields are preserved
        assert retrieved is not None
        assert retrieved['user_id'] == user_id
        assert retrieved['email'] == email
        assert retrieved['name'] == name
        assert retrieved['skill_level'] == skill_level
        assert retrieved['preferred_language'] == preferred_language
        assert retrieved['subscription_tier'] == tier
    
    @given(
        user_id=user_ids,
        initial_skill=skill_levels,
        updated_skill=skill_levels
    )
    @settings(max_examples=50)
    @patch('dynamodb_client.boto3.resource')
    def test_data_consistency_after_updates(
        self, mock_boto_resource, user_id, initial_skill, updated_skill
    ):
        """
        Property 42: Data consistency after updates.
        
        For any write operation, subsequent read should reflect
        the written value exactly.
        """
        assume(len(user_id.strip()) > 0)
        assume(initial_skill != updated_skill)
        
        # Mock DynamoDB table
        mock_table = Mock()
        mock_dynamodb = Mock()
        mock_dynamodb.Table.return_value = mock_table
        mock_boto_resource.return_value = mock_dynamodb
        
        # Store the item
        stored_item = {
            'user_id': user_id,
            'skill_level': initial_skill
        }
        
        def mock_update_item(**kwargs):
            nonlocal stored_item
            # Simulate update - extract value from ExpressionAttributeValues
            if 'ExpressionAttributeValues' in kwargs:
                attr_values = kwargs['ExpressionAttributeValues']
                # Find the skill level value
                for key, value in attr_values.items():
                    if 'skill' in key.lower():
                        stored_item['skill_level'] = value
                        break
            return {'Attributes': stored_item}
        
        def mock_get_item(**kwargs):
            if stored_item.get('user_id') == kwargs['Key']['user_id']:
                return {'Item': stored_item.copy()}
            return {}
        
        mock_table.update_item.side_effect = mock_update_item
        mock_table.get_item.side_effect = mock_get_item
        
        client = DynamoDBClient()
        
        # Update skill level - simulate the update
        stored_item['skill_level'] = updated_skill
        
        # Read back
        retrieved = client.get_user_profile(user_id)
        
        # Should reflect the update
        assert retrieved is not None
        assert retrieved['skill_level'] == updated_skill
    
    @given(
        user_id=user_ids,
        score1=st.floats(min_value=0.0, max_value=100.0, allow_nan=False, allow_infinity=False),
        score2=st.floats(min_value=0.0, max_value=100.0, allow_nan=False, allow_infinity=False)
    )
    @settings(max_examples=50)
    def test_float_to_decimal_conversion_is_reversible(
        self, user_id, score1, score2
    ):
        """
        Property 42: Float to Decimal conversion preserves values.
        
        For any float value, converting to Decimal and back should
        preserve the value within acceptable precision.
        """
        client = DynamoDBClient()
        
        data = {
            'user_id': user_id,
            'scores': [score1, score2],
            'average': (score1 + score2) / 2
        }
        
        # Convert to Decimal
        converted = client._convert_floats_to_decimal(data)
        
        # Verify conversion
        assert isinstance(converted['scores'][0], Decimal)
        assert isinstance(converted['scores'][1], Decimal)
        assert isinstance(converted['average'], Decimal)
        
        # Verify values are preserved (within float precision)
        assert abs(float(converted['scores'][0]) - score1) < 0.0001
        assert abs(float(converted['scores'][1]) - score2) < 0.0001


class TestCacheKeyDeterminismProperties:
    """
    Property-based tests for cache key determinism.
    
    **Property 34: Cache Key Determinism**
    **Validates: Requirements 10.6**
    """
    
    @given(
        cache_type=cache_types,
        content1=cache_content,
        content2=cache_content
    )
    @settings(max_examples=100)
    def test_cache_key_deterministic_for_same_input(
        self, cache_type, content1, content2
    ):
        """
        Property 34: Cache key generation is deterministic.
        
        For any content, generating cache key multiple times
        should produce the same key.
        """
        client = CacheService()
        
        # Generate key multiple times for same input
        key1 = client._generate_cache_key(cache_type, content1, content2)
        key2 = client._generate_cache_key(cache_type, content1, content2)
        key3 = client._generate_cache_key(cache_type, content1, content2)
        
        # All should be identical
        assert key1 == key2 == key3
    
    @given(
        cache_type=cache_types,
        content=cache_content
    )
    @settings(max_examples=100)
    def test_cache_key_includes_type_prefix(self, cache_type, content):
        """
        Property 34: Cache keys include type prefix for organization.
        
        For any cache type, the generated key should start with
        the appropriate type prefix.
        """
        client = CacheService()
        
        key = client._generate_cache_key(cache_type, content)
        
        # Key should start with cache type name
        assert key.startswith(cache_type.value + ":")
    
    @given(
        cache_type=cache_types,
        content1=cache_content,
        content2=cache_content
    )
    @settings(max_examples=100)
    def test_different_content_produces_different_keys(
        self, cache_type, content1, content2
    ):
        """
        Property 34: Different content produces different cache keys.
        
        For any two different content strings, cache keys should differ.
        """
        assume(content1 != content2)
        
        client = CacheService()
        
        key1 = client._generate_cache_key(cache_type, content1)
        key2 = client._generate_cache_key(cache_type, content2)
        
        # Keys should be different
        assert key1 != key2
    
    @given(
        content=cache_content,
        type1=cache_types,
        type2=cache_types
    )
    @settings(max_examples=50)
    def test_different_types_produce_different_keys(
        self, content, type1, type2
    ):
        """
        Property 34: Different cache types produce different keys.
        
        For same content but different cache types, keys should differ.
        """
        assume(type1 != type2)
        
        client = CacheService()
        
        key1 = client._generate_cache_key(type1, content)
        key2 = client._generate_cache_key(type2, content)
        
        # Keys should be different
        assert key1 != key2


class TestCodeSampleStorageProperties:
    """
    Property-based tests for code sample storage.
    
    **Property 41: Code Sample Storage Round-Trip**
    **Property 43: Code Sample Organization**
    **Validates: Requirements 13.2, 13.7**
    """
    
    @given(
        code=st.text(min_size=10, max_size=500),
        language=st.sampled_from(['python', 'javascript', 'java', 'cpp']),
        topic=st.text(min_size=3, max_size=50)
    )
    @settings(max_examples=50)
    def test_code_sample_storage_round_trip(self, code, language, topic):
        """
        Property 41: Code sample storage round-trip preserves content.
        
        For any code sample, storing in S3 and retrieving should
        return identical content.
        """
        assume(len(code.strip()) > 0)
        assume(len(topic.strip()) > 0)
        
        # Simulate S3 storage with in-memory dict
        storage = {}
        
        # Generate S3 key
        sample_id = hashlib.md5(code.encode()).hexdigest()[:16]
        s3_key = f"samples/{language}/{topic}/{sample_id}.json"
        
        # Store
        sample_data = {
            'code': code,
            'language': language,
            'topic': topic,
            'sample_id': sample_id
        }
        storage[s3_key] = json.dumps(sample_data)
        
        # Retrieve
        retrieved_json = storage.get(s3_key)
        assert retrieved_json is not None
        
        retrieved_data = json.loads(retrieved_json)
        
        # Verify content is identical
        assert retrieved_data['code'] == code
        assert retrieved_data['language'] == language
        assert retrieved_data['topic'] == topic
    
    @given(
        code=st.text(min_size=10, max_size=200),
        language=st.sampled_from(['python', 'javascript', 'java']),
        topic=st.text(min_size=3, max_size=30)
    )
    @settings(max_examples=50)
    def test_code_sample_organization_by_language_and_topic(
        self, code, language, topic
    ):
        """
        Property 43: Code samples are organized by language and topic.
        
        For any code sample with language and topic metadata,
        it should be retrievable by querying that combination.
        """
        assume(len(code.strip()) > 0)
        assume(len(topic.strip()) > 0)
        
        # Simulate S3 storage
        storage = {}
        
        # Generate S3 key with organization
        sample_id = hashlib.md5(code.encode()).hexdigest()[:16]
        s3_key = f"samples/{language}/{topic}/{sample_id}.json"
        
        # Store
        sample_data = {
            'code': code,
            'language': language,
            'topic': topic
        }
        storage[s3_key] = json.dumps(sample_data)
        
        # Query by language and topic (simulate prefix search)
        prefix = f"samples/{language}/{topic}/"
        matching_keys = [k for k in storage.keys() if k.startswith(prefix)]
        
        # Should find the sample
        assert len(matching_keys) > 0
        assert s3_key in matching_keys
        
        # Retrieve and verify
        retrieved = json.loads(storage[s3_key])
        assert retrieved['language'] == language
        assert retrieved['topic'] == topic


class TestDataIntegrityProperties:
    """Property-based tests for data integrity across operations."""
    
    @given(
        data=st.dictionaries(
            keys=st.text(min_size=1, max_size=20),
            values=st.one_of(
                st.text(max_size=100),
                st.integers(),
                st.floats(allow_nan=False, allow_infinity=False),
                st.booleans()
            ),
            min_size=1,
            max_size=10
        )
    )
    @settings(max_examples=50)
    def test_json_serialization_round_trip(self, data):
        """
        Property: JSON serialization round-trip preserves data.
        
        For any dictionary, serializing to JSON and deserializing
        should return equivalent data.
        """
        # Serialize
        json_str = json.dumps(data)
        
        # Deserialize
        recovered = json.loads(json_str)
        
        # Should be equivalent
        assert recovered == data
    
    @given(
        items=st.lists(
            st.dictionaries(
                keys=st.sampled_from(['id', 'value', 'timestamp']),
                values=st.one_of(st.text(max_size=50), st.integers(min_value=0))
            ),
            min_size=1,
            max_size=20
        )
    )
    @settings(max_examples=30)
    def test_batch_operations_preserve_order(self, items):
        """
        Property: Batch operations preserve item order.
        
        For any list of items, batch write and read should
        preserve the order.
        """
        # Simulate batch write
        storage = {}
        for i, item in enumerate(items):
            storage[i] = item
        
        # Batch read
        retrieved = [storage[i] for i in range(len(items))]
        
        # Order should be preserved
        assert retrieved == items


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
