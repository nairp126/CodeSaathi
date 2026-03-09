"""
X-Ray instrumentation utilities for Lambda functions

This module provides X-Ray tracing instrumentation for AWS SDK calls,
HTTP requests, and custom subsegments for detailed tracing.

Requirements: 12.2
"""

import os
import logging

logger = logging.getLogger(__name__)

# Try to import X-Ray SDK, but make it optional
try:
    from aws_xray_sdk.core import xray_recorder, patch_all
    
    # Configure X-Ray recorder
    xray_recorder.configure(
        service='CodeSaathi',
        sampling=True,
        context_missing='LOG_ERROR'
    )
    
    # Patch AWS SDK and HTTP libraries for automatic tracing
    patch_all()
    
    XRAY_AVAILABLE = True
    logger.info("X-Ray SDK loaded successfully")
except ImportError:
    logger.warning("X-Ray SDK not available, tracing disabled")
    XRAY_AVAILABLE = False
    
    # Create dummy objects for when X-Ray is not available
    class DummyRecorder:
        def configure(self, **kwargs):
            pass
        def begin_subsegment(self, name):
            return DummySubsegment()
        def end_subsegment(self):
            pass
    
    class DummySubsegment:
        def __enter__(self):
            return self
        def __exit__(self, *args):
            pass
        def put_annotation(self, key, value):
            pass
        def put_metadata(self, key, value, namespace='default'):
            pass
    
    xray_recorder = DummyRecorder()


def trace_subsegment(name: str):
    """
    Decorator to create a custom X-Ray subsegment for a function.
    
    Usage:
        @trace_subsegment('my_function')
        def my_function():
            # function code
    
    Args:
        name: Name of the subsegment
        
    Returns:
        Decorator function
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            with xray_recorder.capture(name):
                return func(*args, **kwargs)
        return wrapper
    return decorator


def add_annotation(key: str, value: str) -> None:
    """
    Add an annotation to the current X-Ray segment.
    Annotations are indexed and can be used for filtering traces.
    
    Args:
        key: Annotation key
        value: Annotation value
    """
    try:
        xray_recorder.put_annotation(key, value)
    except Exception:
        # Silently fail if X-Ray is not available
        pass


def add_metadata(namespace: str, key: str, value: any) -> None:
    """
    Add metadata to the current X-Ray segment.
    Metadata is not indexed but provides additional context.
    
    Args:
        namespace: Metadata namespace
        key: Metadata key
        value: Metadata value (can be any JSON-serializable type)
    """
    try:
        xray_recorder.put_metadata(key, value, namespace)
    except Exception:
        # Silently fail if X-Ray is not available
        pass
