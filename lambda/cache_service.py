"""
ElastiCache Redis client with circuit breaker pattern.

This module provides a caching service with circuit breaker for graceful degradation,
deterministic cache key generation, and configurable TTLs for different content types.
"""

import hashlib
import json
import logging
import time
from typing import Any, Optional, Dict
from enum import Enum

try:
    import redis
    REDIS_AVAILABLE = True
except ImportError:
    REDIS_AVAILABLE = False
    logging.warning("redis package not available, cache will be disabled")

logger = logging.getLogger(__name__)


class CacheType(Enum):
    """Cache content types with their TTLs."""
    EXPLANATION = 3600  # 1 hour
    TRANSLATION = 86400  # 24 hours
    ERROR = 7200  # 2 hours
    SESSION = 1800  # 30 minutes
    QUERY = 3600  # 1 hour
    QUERY_INTENT = 3600  # 1 hour
    QUERY_SOLUTION = 3600  # 1 hour


class CircuitBreakerState(Enum):
    """Circuit breaker states."""
    CLOSED = "closed"  # Normal operation
    OPEN = "open"  # Failing, skip cache
    HALF_OPEN = "half_open"  # Testing if recovered


class CircuitBreaker:
    """
    Circuit breaker for cache operations.
    
    Prevents cascading failures by opening the circuit after a threshold
    of failures and periodically testing if the service has recovered.
    """
    
    def __init__(
        self,
        failure_threshold: int = 5,
        recovery_timeout: int = 60,
        success_threshold: int = 2
    ):
        """
        Initialize circuit breaker.
        
        Args:
            failure_threshold: Number of failures before opening circuit
            recovery_timeout: Seconds to wait before testing recovery
            success_threshold: Consecutive successes needed to close circuit
        """
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.success_threshold = success_threshold
        
        self.failure_count = 0
        self.success_count = 0
        self.last_failure_time = 0
        self.state = CircuitBreakerState.CLOSED
    
    def is_open(self) -> bool:
        """Check if circuit is open (cache unavailable)."""
        if self.state == CircuitBreakerState.OPEN:
            # Check if recovery timeout has passed
            if time.time() - self.last_failure_time >= self.recovery_timeout:
                logger.info("Circuit breaker entering HALF_OPEN state")
                self.state = CircuitBreakerState.HALF_OPEN
                return False
            return True
        return False
    
    def record_success(self) -> None:
        """Record a successful operation."""
        if self.state == CircuitBreakerState.HALF_OPEN:
            self.success_count += 1
            if self.success_count >= self.success_threshold:
                logger.info("Circuit breaker closing after successful recovery")
                self.state = CircuitBreakerState.CLOSED
                self.failure_count = 0
                self.success_count = 0
        elif self.state == CircuitBreakerState.CLOSED:
            # Reset failure count on success
            self.failure_count = 0
    
    def record_failure(self) -> None:
        """Record a failed operation."""
        self.last_failure_time = time.time()
        
        if self.state == CircuitBreakerState.HALF_OPEN:
            logger.warning("Circuit breaker reopening after failure in HALF_OPEN")
            self.state = CircuitBreakerState.OPEN
            self.success_count = 0
        elif self.state == CircuitBreakerState.CLOSED:
            self.failure_count += 1
            if self.failure_count >= self.failure_threshold:
                logger.warning(
                    f"Circuit breaker opening after {self.failure_count} failures"
                )
                self.state = CircuitBreakerState.OPEN


class CacheService:
    """
    ElastiCache Redis client with circuit breaker pattern.
    
    Provides caching with graceful degradation, deterministic key generation,
    and configurable TTLs for different content types.
    """
    
    def __init__(
        self,
        host: str = "localhost",
        port: int = 6379,
        db: int = 0,
        password: Optional[str] = None,
        socket_timeout: int = 5,
        socket_connect_timeout: int = 5,
        ssl: bool = False,
        ssl_cert_reqs: str = "required"
    ):
        """
        Initialize cache service.
        
        Args:
            host: Redis host
            port: Redis port
            db: Redis database number
            password: Redis password (optional)
            socket_timeout: Socket timeout in seconds
            socket_connect_timeout: Connection timeout in seconds
            ssl: Enable SSL/TLS encryption
            ssl_cert_reqs: SSL certificate requirements ('required', 'optional', 'none')
        """
        self.host = host
        self.port = port
        self.db = db
        
        self.circuit_breaker = CircuitBreaker(
            failure_threshold=5,
            recovery_timeout=60,
            success_threshold=2
        )
        
        self.redis_client = None
        
        if REDIS_AVAILABLE:
            try:
                # Configure SSL/TLS if enabled
                connection_kwargs = {
                    'host': host,
                    'port': port,
                    'db': db,
                    'password': password,
                    'socket_timeout': socket_timeout,
                    'socket_connect_timeout': socket_connect_timeout,
                    'decode_responses': True
                }
                
                if ssl:
                    import ssl as ssl_module
                    connection_kwargs['ssl'] = True
                    connection_kwargs['ssl_cert_reqs'] = getattr(
                        ssl_module,
                        f'CERT_{ssl_cert_reqs.upper()}',
                        ssl_module.CERT_REQUIRED
                    )
                    logger.info("SSL/TLS encryption enabled for Redis connection")
                
                self.redis_client = redis.Redis(**connection_kwargs)
                
                # Test connection
                self.redis_client.ping()
                logger.info(f"Initialized CacheService connected to {host}:{port}")
            except Exception as e:
                logger.warning(f"Failed to connect to Redis: {e}")
                self.redis_client = None
        else:
            logger.warning("Redis not available, cache will be disabled")
    
    def _generate_cache_key(
        self,
        cache_type: CacheType,
        *args: Any,
        **kwargs: Any
    ) -> str:
        """
        Generate deterministic cache key using content hashing.
        
        Args:
            cache_type: Type of cached content
            *args: Positional arguments to include in key
            **kwargs: Keyword arguments to include in key
            
        Returns:
            Deterministic cache key
        """
        # Create a deterministic representation
        key_parts = [cache_type.name]
        
        # Add positional arguments
        for arg in args:
            if isinstance(arg, (dict, list)):
                # Sort dict keys for determinism
                key_parts.append(json.dumps(arg, sort_keys=True))
            else:
                key_parts.append(str(arg))
        
        # Add keyword arguments (sorted for determinism)
        for k in sorted(kwargs.keys()):
            key_parts.append(f"{k}={kwargs[k]}")
        
        # Create hash of combined parts
        combined = "|".join(key_parts)
        hash_value = hashlib.sha256(combined.encode()).hexdigest()[:16]
        
        # Format: cachetype:hash
        cache_key = f"{cache_type.name.lower()}:{hash_value}"
        
        return cache_key
    
    def get(
        self,
        cache_type: CacheType,
        *args: Any,
        **kwargs: Any
    ) -> Optional[str]:
        """
        Get cached value.
        
        Args:
            cache_type: Type of cached content
            *args: Arguments for key generation
            **kwargs: Keyword arguments for key generation
            
        Returns:
            Cached value or None if not found or cache unavailable
        """
        # Check if cache is available
        if not self.redis_client or self.circuit_breaker.is_open():
            logger.debug("Cache unavailable, skipping get")
            return None
        
        try:
            cache_key = self._generate_cache_key(cache_type, *args, **kwargs)
            value = self.redis_client.get(cache_key)
            
            if value:
                logger.debug(f"Cache hit: {cache_key}")
                self.circuit_breaker.record_success()
                return value
            else:
                logger.debug(f"Cache miss: {cache_key}")
                self.circuit_breaker.record_success()
                return None
                
        except Exception as e:
            logger.warning(f"Cache get error: {e}")
            self.circuit_breaker.record_failure()
            return None
    
    def set(
        self,
        cache_type: CacheType,
        value: str,
        *args: Any,
        ttl: Optional[int] = None,
        **kwargs: Any
    ) -> bool:
        """
        Set cached value with TTL.
        
        Args:
            cache_type: Type of cached content
            value: Value to cache
            *args: Arguments for key generation
            ttl: Time to live in seconds (uses cache_type default if None)
            **kwargs: Keyword arguments for key generation
            
        Returns:
            True if successful, False otherwise
        """
        # Check if cache is available
        if not self.redis_client or self.circuit_breaker.is_open():
            logger.debug("Cache unavailable, skipping set")
            return False
        
        try:
            cache_key = self._generate_cache_key(cache_type, *args, **kwargs)
            
            # Use cache type's default TTL if not specified
            if ttl is None:
                ttl = cache_type.value
            
            self.redis_client.setex(cache_key, ttl, value)
            logger.debug(f"Cache set: {cache_key} (TTL: {ttl}s)")
            
            self.circuit_breaker.record_success()
            return True
            
        except Exception as e:
            logger.warning(f"Cache set error: {e}")
            self.circuit_breaker.record_failure()
            return False
    
    def invalidate(self, pattern: str) -> int:
        """
        Invalidate cache entries matching pattern.
        
        Args:
            pattern: Redis key pattern (e.g., "explanation:*")
            
        Returns:
            Number of keys deleted
        """
        # Check if cache is available
        if not self.redis_client or self.circuit_breaker.is_open():
            logger.debug("Cache unavailable, skipping invalidate")
            return 0
        
        try:
            # Find matching keys
            keys = list(self.redis_client.scan_iter(match=pattern))
            
            if keys:
                deleted = self.redis_client.delete(*keys)
                logger.info(f"Invalidated {deleted} cache entries matching {pattern}")
                self.circuit_breaker.record_success()
                return deleted
            else:
                logger.debug(f"No cache entries found matching {pattern}")
                self.circuit_breaker.record_success()
                return 0
                
        except Exception as e:
            logger.warning(f"Cache invalidate error: {e}")
            self.circuit_breaker.record_failure()
            return 0
    
    def delete(
        self,
        cache_type: CacheType,
        *args: Any,
        **kwargs: Any
    ) -> bool:
        """
        Delete specific cache entry.
        
        Args:
            cache_type: Type of cached content
            *args: Arguments for key generation
            **kwargs: Keyword arguments for key generation
            
        Returns:
            True if deleted, False otherwise
        """
        # Check if cache is available
        if not self.redis_client or self.circuit_breaker.is_open():
            logger.debug("Cache unavailable, skipping delete")
            return False
        
        try:
            cache_key = self._generate_cache_key(cache_type, *args, **kwargs)
            deleted = self.redis_client.delete(cache_key)
            
            if deleted:
                logger.debug(f"Cache deleted: {cache_key}")
            
            self.circuit_breaker.record_success()
            return bool(deleted)
            
        except Exception as e:
            logger.warning(f"Cache delete error: {e}")
            self.circuit_breaker.record_failure()
            return False
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get cache statistics.
        
        Returns:
            Dictionary with cache stats
        """
        if not self.redis_client or self.circuit_breaker.is_open():
            return {
                'available': False,
                'circuit_breaker_state': self.circuit_breaker.state.value
            }
        
        try:
            info = self.redis_client.info('stats')
            
            stats = {
                'available': True,
                'circuit_breaker_state': self.circuit_breaker.state.value,
                'total_connections': info.get('total_connections_received', 0),
                'total_commands': info.get('total_commands_processed', 0),
                'keyspace_hits': info.get('keyspace_hits', 0),
                'keyspace_misses': info.get('keyspace_misses', 0)
            }
            
            # Calculate hit rate
            hits = stats['keyspace_hits']
            misses = stats['keyspace_misses']
            total = hits + misses
            
            if total > 0:
                stats['hit_rate'] = hits / total
            else:
                stats['hit_rate'] = 0.0
            
            self.circuit_breaker.record_success()
            return stats
            
        except Exception as e:
            logger.warning(f"Failed to get cache stats: {e}")
            self.circuit_breaker.record_failure()
            return {
                'available': False,
                'circuit_breaker_state': self.circuit_breaker.state.value,
                'error': str(e)
            }
    
    def is_available(self) -> bool:
        """
        Check if cache is available.
        
        Returns:
            True if cache is available, False otherwise
        """
        if not self.redis_client or self.circuit_breaker.is_open():
            return False
        
        try:
            self.redis_client.ping()
            self.circuit_breaker.record_success()
            return True
        except Exception as e:
            logger.warning(f"Cache availability check failed: {e}")
            self.circuit_breaker.record_failure()
            return False
