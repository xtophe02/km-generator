import os
import logging
from typing import Tuple, List, Optional
import googlemaps
from config import GOOGLE_MAPS_API_KEY, DATABASE_PATH
import sqlite3
from contextlib import contextmanager
from utils.api_tracker import APITracker
import streamlit as st

logger = logging.getLogger(__name__)

class DistanceCalculator:
    """Calculate distances between addresses using Google Maps API."""
    
    def __init__(self):
        """Initialize Google Maps client."""
        self.gmaps = googlemaps.Client(key=GOOGLE_MAPS_API_KEY)
        self.memory_cache = {}  # In-memory cache (fastest)
        # Use the tracker from session state if available
        self.api_tracker = st.session_state.get('api_tracker', APITracker())
    
    @contextmanager
    def _get_db_connection(self):
        """Get database connection with context manager."""
        conn = None
        try:
            conn = sqlite3.connect(DATABASE_PATH)
            conn.row_factory = sqlite3.Row
            yield conn
        finally:
            if conn:
                conn.close()

    def _get_cached_distance(self, origin: str, destination: str) -> Optional[float]:
        """Get distance from database cache."""
        try:
            with self._get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT distance 
                    FROM distances 
                    WHERE (origin = ? AND destination = ?)
                    OR (origin = ? AND destination = ?)
                """, (origin, destination, destination, origin))
                result = cursor.fetchone()
                return float(result['distance']) if result else None
        except Exception as e:
            logger.error(f"Error getting cached distance: {e}")
            return None

    def _cache_distance(self, origin: str, destination: str, distance: float):
        """Cache distance in database."""
        try:
            with self._get_db_connection() as conn:
                cursor = conn.cursor()
                # Round distance to 2 decimal places before caching
                rounded_distance = round(distance, 2)
                cursor.execute("""
                    INSERT INTO distances (origin, destination, distance)
                    VALUES (?, ?, ?), (?, ?, ?)
                    ON CONFLICT(origin, destination) 
                    DO UPDATE SET distance = excluded.distance
                """, (
                    origin, destination, rounded_distance,
                    destination, origin, rounded_distance  # Cache reverse direction too
                ))
                conn.commit()
                logger.info(f"Cached distance: {origin} ↔ {destination} = {rounded_distance:.2f}km")
        except Exception as e:
            logger.error(f"Error caching distance: {e}")

    def calculate_distance(self, origin: str, destination: str) -> Tuple[float, bool]:
        """Calculate distance between two addresses."""
        cache_key = f"{origin}|{destination}"
        
        # Check memory cache first
        if cache_key in self.memory_cache:
            self.api_tracker.increment_memory_cache()
            return self.memory_cache[cache_key], True
        
        # Check database cache next
        cached_distance = self._get_cached_distance(origin, destination)
        if cached_distance is not None:
            self.api_tracker.increment_db_cache()
            self.memory_cache[cache_key] = cached_distance
            return cached_distance, True
        
        # Cache miss - need to call API
        self.api_tracker.increment_cache_miss()
        try:
            self.api_tracker.increment_google()
            result = self.gmaps.distance_matrix(
                origins=[origin],
                destinations=[destination],
                mode="driving",
                units="metric"
            )
            
            if result['status'] == 'OK':
                element = result['rows'][0]['elements'][0]
                if element['status'] == 'OK':
                    distance = element['distance']['value'] / 1000
                    # Cache the result in both memory and database
                    self._cache_distance(origin, destination, distance)
                    self.memory_cache[cache_key] = distance
                    return distance, True
                elif element['status'] == 'OVER_QUERY_LIMIT':
                    logger.error("Google Maps API quota exceeded (element level)")
                    self.api_tracker.set_quota_exceeded(True)
                    return 10.0, False
            elif result['status'] in ('OVER_QUERY_LIMIT', 'OVER_DAILY_LIMIT'):
                logger.error(f"Google Maps API quota exceeded: {result['status']}")
                self.api_tracker.set_quota_exceeded(True)
                return 10.0, False

            logger.warning(f"Invalid response from Google Maps API: {result}")
            return 10.0, False
            
        except Exception as e:
            logger.error(f"Error calculating distance: {e}")
            return 10.0, False

    def _load_all_cached_distances(self, addresses: List[str]) -> dict:
        """Load all cached distances for given addresses in a single query."""
        cached = {}
        try:
            with self._get_db_connection() as conn:
                cursor = conn.cursor()
                # Use IN clause to get all relevant distances in one query
                placeholders = ','.join('?' * len(addresses))
                cursor.execute(f"""
                    SELECT origin, destination, distance
                    FROM distances
                    WHERE origin IN ({placeholders}) AND destination IN ({placeholders})
                """, addresses + addresses)
                for row in cursor.fetchall():
                    key = f"{row['origin']}|{row['destination']}"
                    cached[key] = float(row['distance'])
        except Exception as e:
            logger.error(f"Error loading cached distances: {e}")
        return cached

    def build_distance_matrix(self, office_address: str, site_addresses: List[str]) -> None:
        """Build a distance matrix for all locations, skipping cached distances."""
        logger.info("Building distance matrix...")
        all_addresses = [office_address] + site_addresses

        # For very large datasets, skip pre-building and rely on on-demand caching
        # This prevents hitting API quota limits
        MAX_ADDRESSES_FOR_MATRIX = 100
        if len(all_addresses) > MAX_ADDRESSES_FOR_MATRIX:
            logger.warning(f"Too many addresses ({len(all_addresses)}) for full matrix build. "
                          f"Will fetch distances on-demand and cache them.")
            # Still load existing cached distances into memory
            cached_distances = self._load_all_cached_distances(all_addresses)
            for key, distance in cached_distances.items():
                self.memory_cache[key] = distance
            logger.info(f"Loaded {len(cached_distances)} cached distances into memory")
            return

        # Load all cached distances in a single query (much faster than individual queries)
        cached_distances = self._load_all_cached_distances(all_addresses)
        logger.info(f"Found {len(cached_distances)} cached distances")

        # Load cached into memory and find uncached pairs
        uncached_origins = set()
        for origin in all_addresses:
            for destination in all_addresses:
                if origin != destination:
                    cache_key = f"{origin}|{destination}"
                    if cache_key in cached_distances:
                        self.memory_cache[cache_key] = cached_distances[cache_key]
                    else:
                        uncached_origins.add(origin)

        if not uncached_origins:
            logger.info("All distances already cached - no API calls needed")
            return

        uncached_origins = list(uncached_origins)
        logger.info(f"Need to fetch distances from {len(uncached_origins)} uncached origins")

        # Google Maps API limit: max 25 origins x 25 destinations = 625 elements per request
        # We'll use smaller batches to be safe and avoid quota issues
        ORIGIN_BATCH = 10
        DEST_BATCH = 10

        try:
            for i in range(0, len(uncached_origins), ORIGIN_BATCH):
                origin_batch = uncached_origins[i:i + ORIGIN_BATCH]

                for j in range(0, len(all_addresses), DEST_BATCH):
                    dest_batch = all_addresses[j:j + DEST_BATCH]

                    # Track this API call
                    self.api_tracker.increment_google()
                    result = self.gmaps.distance_matrix(
                        origins=origin_batch,
                        destinations=dest_batch,
                        mode="driving",
                        units="metric"
                    )

                    if result['status'] == 'OK':
                        for oi, row in enumerate(result['rows']):
                            origin = origin_batch[oi]
                            for di, element in enumerate(row['elements']):
                                destination = dest_batch[di]
                                if element['status'] == 'OK':
                                    distance = element['distance']['value'] / 1000
                                    self._cache_distance(origin, destination, distance)
                                    # Also add to memory cache for immediate use
                                    self.memory_cache[f"{origin}|{destination}"] = distance
                                    self.memory_cache[f"{destination}|{origin}"] = distance
                                elif element['status'] == 'OVER_QUERY_LIMIT':
                                    logger.error("Google Maps API quota exceeded in distance matrix")
                                    self.api_tracker.set_quota_exceeded(True)
                                    return
                    elif result['status'] in ('OVER_QUERY_LIMIT', 'OVER_DAILY_LIMIT'):
                        logger.error(f"Google Maps API quota exceeded: {result['status']}")
                        self.api_tracker.set_quota_exceeded(True)
                        return
                    else:
                        logger.error(f"Error in batch: {result['status']}")
                
        except Exception as e:
            logger.error(f"Error calculating distance matrix: {e}") 