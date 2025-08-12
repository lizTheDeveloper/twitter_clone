"""
Redis connection and client management.

This module provides Redis connection setup for caching and session storage
with connection pooling and error handling.
"""

import json
from typing import Any, Dict, List, Optional, Union

import redis.asyncio as redis
from redis.asyncio import ConnectionPool

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)

# Create Redis connection pool
redis_pool = ConnectionPool.from_url(
    str(settings.redis_url),
    max_connections=settings.redis_pool_size,
    decode_responses=True,
    retry_on_timeout=True,
    health_check_interval=30,
)


class RedisClient:
    """Redis client wrapper with common operations."""
    
    def __init__(self):
        self.redis_client = redis.Redis(connection_pool=redis_pool)
    
    async def get(self, key: str) -> Optional[str]:
        """
        Get value from Redis.
        
        Args:
            key: Redis key
            
        Returns:
            Value if exists, None otherwise
        """
        try:
            value = await self.redis_client.get(key)
            logger.debug("Redis GET", key=key, value_exists=value is not None)
            return value
        except Exception as error:
            logger.error("Redis GET error", key=key, error=str(error))
            return None
    
    async def set(
        self,
        key: str,
        value: Union[str, bytes],
        expire: Optional[int] = None,
    ) -> bool:
        """
        Set value in Redis.
        
        Args:
            key: Redis key
            value: Value to set
            expire: Expiration time in seconds
            
        Returns:
            True if successful, False otherwise
        """
        try:
            result = await self.redis_client.set(key, value, ex=expire)
            logger.debug("Redis SET", key=key, expire=expire, success=result)
            return result
        except Exception as error:
            logger.error("Redis SET error", key=key, error=str(error))
            return False
    
    async def delete(self, key: str) -> bool:
        """
        Delete key from Redis.
        
        Args:
            key: Redis key to delete
            
        Returns:
            True if successful, False otherwise
        """
        try:
            result = await self.redis_client.delete(key)
            logger.debug("Redis DELETE", key=key, success=result > 0)
            return result > 0
        except Exception as error:
            logger.error("Redis DELETE error", key=key, error=str(error))
            return False
    
    async def exists(self, key: str) -> bool:
        """
        Check if key exists in Redis.
        
        Args:
            key: Redis key to check
            
        Returns:
            True if key exists, False otherwise
        """
        try:
            result = await self.redis_client.exists(key)
            logger.debug("Redis EXISTS", key=key, exists=result > 0)
            return result > 0
        except Exception as error:
            logger.error("Redis EXISTS error", key=key, error=str(error))
            return False
    
    async def expire(self, key: str, seconds: int) -> bool:
        """
        Set expiration time for key.
        
        Args:
            key: Redis key
            seconds: Expiration time in seconds
            
        Returns:
            True if successful, False otherwise
        """
        try:
            result = await self.redis_client.expire(key, seconds)
            logger.debug("Redis EXPIRE", key=key, seconds=seconds, success=result)
            return result
        except Exception as error:
            logger.error("Redis EXPIRE error", key=key, error=str(error))
            return False
    
    async def ttl(self, key: str) -> int:
        """
        Get time to live for key.
        
        Args:
            key: Redis key
            
        Returns:
            TTL in seconds, -1 if no expiration, -2 if key doesn't exist
        """
        try:
            result = await self.redis_client.ttl(key)
            logger.debug("Redis TTL", key=key, ttl=result)
            return result
        except Exception as error:
            logger.error("Redis TTL error", key=key, error=str(error))
            return -2
    
    async def hget(self, name: str, key: str) -> Optional[str]:
        """
        Get value from hash.
        
        Args:
            name: Hash name
            key: Hash key
            
        Returns:
            Value if exists, None otherwise
        """
        try:
            value = await self.redis_client.hget(name, key)
            logger.debug("Redis HGET", hash_name=name, key=key, value_exists=value is not None)
            return value
        except Exception as error:
            logger.error("Redis HGET error", hash_name=name, key=key, error=str(error))
            return None
    
    async def hset(self, name: str, key: str, value: str) -> bool:
        """
        Set value in hash.
        
        Args:
            name: Hash name
            key: Hash key
            value: Value to set
            
        Returns:
            True if successful, False otherwise
        """
        try:
            result = await self.redis_client.hset(name, key, value)
            logger.debug("Redis HSET", hash_name=name, key=key, success=result >= 0)
            return result >= 0
        except Exception as error:
            logger.error("Redis HSET error", hash_name=name, key=key, error=str(error))
            return False
    
    async def hgetall(self, name: str) -> Dict[str, str]:
        """
        Get all key-value pairs from hash.
        
        Args:
            name: Hash name
            
        Returns:
            Dictionary of key-value pairs
        """
        try:
            result = await self.redis_client.hgetall(name)
            logger.debug("Redis HGETALL", hash_name=name, count=len(result))
            return result
        except Exception as error:
            logger.error("Redis HGETALL error", hash_name=name, error=str(error))
            return {}
    
    async def lpush(self, name: str, *values: str) -> int:
        """
        Push values to the left of a list.
        
        Args:
            name: List name
            *values: Values to push
            
        Returns:
            Length of list after push
        """
        try:
            result = await self.redis_client.lpush(name, *values)
            logger.debug("Redis LPUSH", list_name=name, count=len(values), new_length=result)
            return result
        except Exception as error:
            logger.error("Redis LPUSH error", list_name=name, error=str(error))
            return 0
    
    async def lrange(self, name: str, start: int, end: int) -> List[str]:
        """
        Get range of elements from list.
        
        Args:
            name: List name
            start: Start index
            end: End index
            
        Returns:
            List of values
        """
        try:
            result = await self.redis_client.lrange(name, start, end)
            logger.debug("Redis LRANGE", list_name=name, start=start, end=end, count=len(result))
            return result
        except Exception as error:
            logger.error("Redis LRANGE error", list_name=name, error=str(error))
            return []
    
    async def set_json(self, key: str, data: Dict[str, Any], expire: Optional[int] = None) -> bool:
        """
        Set JSON data in Redis.
        
        Args:
            key: Redis key
            data: Data to serialize as JSON
            expire: Expiration time in seconds
            
        Returns:
            True if successful, False otherwise
        """
        try:
            json_data = json.dumps(data)
            result = await self.set(key, json_data, expire)
            logger.debug("Redis SET JSON", key=key, data_keys=list(data.keys()), success=result)
            return result
        except Exception as error:
            logger.error("Redis SET JSON error", key=key, error=str(error))
            return False
    
    async def get_json(self, key: str) -> Optional[Dict[str, Any]]:
        """
        Get JSON data from Redis.
        
        Args:
            key: Redis key
            
        Returns:
            Deserialized data if exists, None otherwise
        """
        try:
            value = await self.get(key)
            if value is None:
                return None
            data = json.loads(value)
            logger.debug("Redis GET JSON", key=key, data_keys=list(data.keys()) if isinstance(data, dict) else None)
            return data
        except Exception as error:
            logger.error("Redis GET JSON error", key=key, error=str(error))
            return None
    
    async def close(self) -> None:
        """Close Redis connection."""
        try:
            await self.redis_client.close()
            logger.info("Redis connection closed")
        except Exception as error:
            logger.error("Redis close error", error=str(error))


# Global Redis client instance
redis_client = RedisClient()


async def check_redis_connection() -> bool:
    """
    Check if Redis connection is working.
    
    Returns:
        bool: True if connection is successful, False otherwise
    """
    try:
        await redis_client.set("health_check", "ok", expire=60)
        result = await redis_client.get("health_check")
        if result == "ok":
            logger.info("Redis connection successful")
            return True
        return False
    except Exception as error:
        logger.error("Redis connection failed", error=str(error))
        return False


async def get_redis_client() -> RedisClient:
    """
    Get Redis client instance.
    
    Returns:
        RedisClient: Redis client instance
    """
    return redis_client
