import logging
from typing import Dict, Any
from datetime import datetime
import streamlit as st

logger = logging.getLogger(__name__)

class APITracker:
    def __init__(self):
        self.reset_counters()
    
    def reset_counters(self):
        """Reset all counters."""
        if 'api_stats' not in st.session_state:
            st.session_state.api_stats = {
                'google_calls': 0,
                'openai_calls': 0,
                'memory_cache_hits': 0,
                'db_cache_hits': 0,
                'cache_misses': 0,
                'last_reset': datetime.now(),
                'google_quota_exceeded': False
            }
        else:
            st.session_state.api_stats = {
                'google_calls': 0,
                'openai_calls': 0,
                'memory_cache_hits': 0,
                'db_cache_hits': 0,
                'cache_misses': 0,
                'last_reset': datetime.now(),
                'google_quota_exceeded': False
            }
    
    def increment_google(self):
        """Increment Google Maps API counter."""
        st.session_state.api_stats['google_calls'] += 1
        logger.info(f"Google Maps API call made. Total: {st.session_state.api_stats['google_calls']}")
    
    def increment_openai(self):
        """Increment OpenAI API counter."""
        st.session_state.api_stats['openai_calls'] += 1
        logger.info(f"OpenAI API call made. Total: {st.session_state.api_stats['openai_calls']}")
    
    def increment_memory_cache(self):
        st.session_state.api_stats['memory_cache_hits'] += 1
        
    def increment_db_cache(self):
        st.session_state.api_stats['db_cache_hits'] += 1
        
    def increment_cache_miss(self):
        st.session_state.api_stats['cache_misses'] += 1

    def set_quota_exceeded(self, exceeded: bool):
        """Set Google Maps quota exceeded flag."""
        st.session_state.api_stats['google_quota_exceeded'] = exceeded
        if exceeded:
            logger.warning("Google Maps API quota exceeded!")

    def is_quota_exceeded(self) -> bool:
        """Check if Google Maps quota has been exceeded."""
        return st.session_state.api_stats.get('google_quota_exceeded', False)

    def get_counts(self) -> Dict[str, Any]:
        stats = st.session_state.api_stats
        total_requests = (
            stats['memory_cache_hits'] + 
            stats['db_cache_hits'] + 
            stats['cache_misses']
        )
        cache_hit_rate = (
            ((stats['memory_cache_hits'] + stats['db_cache_hits']) / total_requests * 100)
            if total_requests > 0 else 0
        )
        
        return {
            "google_maps": stats['google_calls'],
            "openai": stats['openai_calls'],
            "memory_cache_hits": stats['memory_cache_hits'],
            "db_cache_hits": stats['db_cache_hits'],
            "cache_misses": stats['cache_misses'],
            "cache_hit_rate": f"{cache_hit_rate:.1f}%",
            "since": stats['last_reset'].strftime("%Y-%m-%d %H:%M:%S"),
            "google_quota_exceeded": stats.get('google_quota_exceeded', False)
        } 